-- B233: supported-player completions and city-local Industry-entry reconciliation.
-- Foreign completions are ignored. Current possession can supply N, never civilization E.
if not SPCSafeCallbacks then include('SafeCallbacks')end
SPCIndustryHistory={KEY='SPC_INDUSTRY_WONDER_HISTORY_V1'}
function SPCIndustryHistory.Start(P,shared,onResult)
 local M=SPCIndustryHistory;local copy=SPCCityIdentityRead.Copy
 local d={ready=false,writes=0,published=0};shared.IndustryHistory=d
 local root,fault,busy;local queue,queued={},{}
 local function int(v)return type(v)=='number' and v>=0 and v<1000000000 and v%1==0 end
 local function same(a,b)
  if type(a)~=type(b)then return false end;if type(a)~='table'then return a==b end
  for k,v in pairs(a)do if not same(v,b[k])then return false end end
  for k in pairs(b)do if a[k]==nil then return false end end;return true
 end
 local function code(err)return tostring(err):match('IH_[A-Z_]+') or 'IH_READ_UNAVAILABLE'end
 local function ref(c)return {owner=c:GetOwner(),cityID=c:GetID(),x=c:GetX(),y=c:GetY()}end
 local function validate(v)
  assert(type(v)=='table' and v.version==1 and int(v.startTurn) and int(v.revision)
   and (v.coverage=='COMPLETE' or v.coverage=='UNAVAILABLE') and type(v.records)=='table'
   and type(v.reconciled)=='table','IH_HISTORY_INVALID')
  local n=0
  for id,r in pairs(v.records)do
   assert(type(id)=='string' and id:match('^BUILDING_') and type(r)=='table' and r.kind=='WONDER_COMPLETED'
    and int(r.turn) and r.turn>=v.startTurn and type(r.era)=='string'
    and (r.era=='UNKNOWN' or r.era:match('^ERA_')) and type(r.city)=='table'
    and int(r.city.owner) and int(r.city.cityID) and int(r.city.x) and int(r.city.y)
    and int(r.x) and int(r.y),'IH_RECEIPT_INVALID')
   assert(r.token==nil or (type(r.token)=='string' and r.token:match('^DEV%-B013%-P%d+%-%d+$')),'IH_TOKEN_INVALID')
   n=n+1
  end
  for token,city in pairs(v.reconciled)do
   assert(type(token)=='string' and token:match('^DEV%-B013%-P%d+%-%d+$') and type(city)=='table'
    and int(city.x) and int(city.y) and int(city.turn) and type(city.wonders)=='table','IH_RECONCILIATION_INVALID')
   n=n+1
   for id,observed in pairs(city.wonders)do
    assert(type(id)=='string' and id:match('^BUILDING_') and int(observed) and observed>=v.startTurn,'IH_RECONCILIATION_INVALID')
    n=n+1
   end
  end
  assert(v.revision==n+1,'IH_REVISION_INVALID');return v
 end
 local function project(stage,extra,c)
  extra=extra or {}
  if c then extra.city=c:GetID()end
  extra.historyCoverage=root and root.coverage or 'UNAVAILABLE'
  extra.historyRevision=root and root.revision or 0;extra.reason=extra.reason or fault or 'OK'
  onResult(stage,extra)
 end
 local function log(stage,extra,c)
  if onResult then pcall(project,stage,extra,c)end
 end
 local function failure(stage,err,owner,id,building,revision,reason)
  local ok,text=pcall(tostring,err)
  local detail=ok and text:sub(1,400) or 'IH_UNPRINTABLE_ERROR'
  d.firstFailure=d.firstFailure or {stage=stage,owner=owner,city=id,building=building,
   revision=revision,reason=reason,detail=detail}
  SPCSafeCallbacks.Record(shared,table.concat({'IndustryHistory',stage,tostring(owner),tostring(id),
   tostring(building),tostring(revision)},':'),detail)
 end
 local function hold(err,stage,owner,id,building)
  fault=code(err);d.ready=false;d.error=fault
  failure(stage,err,owner,id,building,root and root.revision,fault)
  -- A missed completion must not become complete history again on cold load.
  -- Preserve the actual readable value, including a write that threw after saving.
  -- One bounded coverage downgrade; never replay the completion or replace corrupt data.
  local gapOK=pcall(function()
   local actual=Game:GetProperty(M.KEY)
   if actual==nil then return end -- absence already restores as unknown, not zero
   local gap=copy(validate(actual));gap.coverage='UNAVAILABLE'
   if not same(gap,actual)then
    P.SetProperty(Game,M.KEY,gap);assert(same(Game:GetProperty(M.KEY),gap),'IH_COVERAGE_WRITE_UNCONFIRMED')
   end
  end)
  d.coverageHeld=gapOK;log('INDUSTRY_HISTORY_HELD',{storeStatus=gapOK and 'COVERAGE_HELD' or 'RESTORE_PRE_EVENT_SAVE'})
 end
 local function commit(old,value)
  validate(value)
  assert(same(Game:GetProperty(M.KEY),old),'IH_STALE_WRITE')
  P.SetProperty(Game,M.KEY,value)
  assert(same(Game:GetProperty(M.KEY),value),'IH_WRITE_UNCONFIRMED')
  assert(not fault,'IH_REENTRANT_FAILURE')
  -- Publish only confirmed authority; no independently written N/E counters.
  root=copy(value);d.ready=true;d.writes=d.writes+1;d.published=d.published+1
 end
 local function ensure()
  if root or fault then return root~=nil and not fault end
  local ok,err=pcall(function()
   local saved=Game:GetProperty(M.KEY)
   if saved~=nil then root=copy(validate(saved));d.ready=true;log('INDUSTRY_HISTORY_RESTORED');return end
   local store=assert(shared.CityProgressionStore,'IH_STORE_UNAVAILABLE')
   local state=store.HistoryStartStatus()
   if state=='WAITING'then return end
   assert(state~='HELD','IH_STORE_UNAVAILABLE')
   local turn=Game.GetCurrentGameTurn();assert(int(turn),'IH_TURN_UNAVAILABLE')
   local value={version=1,startTurn=turn,coverage=state=='FRESH' and 'COMPLETE' or 'UNAVAILABLE',revision=1,records={},reconciled={}}
   commit(nil,value);log('INDUSTRY_HISTORY_INITIALIZED')
  end)
  if not ok then hold(err,'INITIALIZE')end
  return d.ready
 end
 local function eraOf(row)
  local source=row.PrereqTech and P.Info('Technologies',row.PrereqTech)
  if not source and row.PrereqCivic then source=P.Info('Civics',row.PrereqCivic)end
  local era=source and source.EraType
  return type(era)=='string' and P.Info('Eras',era) and era or 'UNKNOWN'
 end
 -- The site locates a readiness stamp only. A token and both entry epochs
 -- prove it current. An unbound receipt can invalidate, never assign, N.
 local reconciledThisSession={}
 local function site(a)return a.x..':'..a.y end
 local function readiness(city)
  local k=site(city)
  local stamp=reconciledThisSession[k] or {}
  reconciledThisSession[k]=stamp
  return stamp
 end
 local function missing(r,id,a,union)
  -- A return may change the native id before the first Industry scan.
  -- Use the Store's original tenure at this site, never a later founding.
  -- Within the same turn only the recorded endpoint distinguishes the city.
  return not r.token and r.city.owner==a.owner and r.city.x==a.x and r.city.y==a.y
   and (a.foundationTurn<r.turn or a.foundationTurn==r.turn and r.city.cityID==a.cityID)
   and not (union and union.wonders[id])
 end
 -- Emit only after authoritative readback. A throw can occur on either
 -- side of enqueue. Keep the committed receipt and never replay the event.
 local function notify(topic,pid,id,building,cause)
  local revision=root.revision
  local ok,err=pcall(shared.FactChanges.Emit,{owner=pid,cityID=id,kinds={'HISTORY'},
   topic=topic,cause=cause,revision=revision})
  if not ok then failure(topic,err,pid,id,building,revision,'IH_NOTIFICATION_UNCONFIRMED')end
  return ok
 end
 local function receipt(q)
  local c=CityManager.GetCity(q.owner,q.cityID)
  assert(c and same(ref(c),q.city),'IH_CITY_CHANGED')
  -- WonderCompleted is the native completion evidence; no second current-building
  -- snapshot can reconstruct completion ownership or improve this event's timing.
  local ok,a=pcall(shared.CityProgressionStore.HistoricalReference,c)
  local token
  if ok then token=a.token
  else failure('BIND',a,q.owner,q.cityID,q.index,root.revision+1,'IH_CITY_BINDING_FAILED')end
  return {kind='WONDER_COMPLETED',turn=q.turn,era=q.era,city=copy(q.city),x=q.x,y=q.y,token=token}
 end
 local function consume(id,q)
  local old=root.records[id]
  if old then
   -- Duplicate delivery never transfers completing credit or rewrites provenance.
   log('INDUSTRY_WONDER_DUPLICATE',{owner=q.owner,city=q.cityID,wonderType=id,readStatus='RETAINED_ORIGINAL'})
   return true
  end
  local r=receipt(q);local nextValue=copy(root)
  nextValue.records[id]=r;nextValue.revision=nextValue.revision+1
  commit(root,nextValue)
  if not r.token then readiness(r.city).requested=true end
  local sent=notify('WONDER_CREDIT',q.owner,q.cityID,q.index,'WONDER_CREDIT_COMMITTED')
  log('INDUSTRY_WONDER_RECORDED',{owner=r.city.owner,city=r.city.cityID,wonderType=id,wonderEra=r.era,
   reason=not sent and 'IH_NOTIFICATION_UNCONFIRMED' or not r.token and 'IH_CITY_BINDING_FAILED' or nil,
   readStatus=r.token and 'BOUND' or 'CITY_CONTINUITY_UNKNOWN'})
  return true
 end
 local function completed(x,y,buildingIndex,owner,cityID)
  if not P.IsTestPlayer(owner) or fault then return end
  local ok,err=pcall(function()
   assert(ensure(),'IH_INITIALIZATION_UNAVAILABLE')
   local row=P.Info('Buildings',buildingIndex)
   assert(row,'IH_BUILDING_UNAVAILABLE')
   if not(row.IsWonder==true or row.IsWonder==1) or row.InternalOnly==true or row.InternalOnly==1 then return end
   assert(row.MaxWorldInstances==1,'IH_NON_UNIQUE_WONDER')
   assert(int(x) and int(y) and int(owner) and int(cityID),'IH_EVENT_INVALID')
   local c=assert(CityManager.GetCity(owner,cityID),'IH_CITY_UNAVAILABLE')
   local city=ref(c);assert(city.owner==owner and city.cityID==cityID,'IH_CITY_CHANGED')
   local q={x=x,y=y,owner=owner,cityID=cityID,city=city,index=row.Index,era=eraOf(row),turn=Game.GetCurrentGameTurn()}
   assert(int(q.turn),'IH_TURN_UNAVAILABLE')
   local id=row.BuildingType
   if queued[id]then return end
   queued[id]=true;queue[#queue+1]={id=id,event=q}
   if busy then return end
   busy=true
   local i=1
   while i<=#queue do
    assert(not fault,'IH_REENTRANT_FAILURE')
    local item=queue[i]
    owner,cityID,buildingIndex=item.event.owner,item.event.cityID,item.event.index
    consume(item.id,item.event);i=i+1
   end
   queue={};queued={};busy=false
  end)
  if not ok then busy=false;queue={};queued={};hold(err,'COMPLETION',owner,cityID,buildingIndex)end
 end
 -- Called only by the existing lawful Industry initialize/return path. A local
 -- scan adds presently verifiable city experience; it cannot manufacture E credit.
 local wonderCatalog
 local function current(old,a)
  return old and old.token==a.token and old.ownerChanges==a.ownerChanges and old.industryEpoch==a.industryEpoch
 end
 function d.NeedsReconcile(c)
  if not d.ready or fault then return true end
  local a=shared.CityProgressionStore.IndustryHistoryStamp(c)
  local old=reconciledThisSession[site(a)]
  return not current(old,a) or old.requested==true
 end
 function d.Reconcile(pid,c)
  assert(d.ready and root and not fault,'IH_HISTORY_UNAVAILABLE')
  assert(not busy,'IH_COMPLETION_IN_PROGRESS')
  assert(c and c:GetOwner()==pid and P.IsTestPlayer(pid),'IH_OWNER_CHANGED')
  local f=shared.EffectiveFacts.Read(pid,c);assert(f.specialization=='INDUSTRY','IH_INDUSTRY_REQUIRED')
  local a=shared.CityProgressionStore.IndustryHistoryStamp(c)
  assert(a.token==f.token,'IH_CITY_CHANGED')
  local k=site(a);local prior=reconciledThisSession[k]
  -- One additional check on an existing synchronization boundary. A missing
  -- building is not proof of completion and does not schedule another scan.
  if current(prior,a) and prior.requested then prior.requested=nil
  else reconciledThisSession[k]=nil end
  if not wonderCatalog then
   local list={}
   for _,row in ipairs(P.Rows('Buildings'))do
    if (row.IsWonder==true or row.IsWonder==1) and not(row.InternalOnly==true or row.InternalOnly==1)then
     assert(row.MaxWorldInstances==1,'IH_NON_UNIQUE_WONDER');list[#list+1]=row
    end
   end
   assert(#list>0,'IH_WONDER_CATALOG_UNAVAILABLE');wonderCatalog=list
  end
  local old=root.reconciled[a.token]
  if old then assert(old.x==c:GetX() and old.y==c:GetY(),'IH_CITY_CHANGED')end
  local now=Game.GetCurrentGameTurn();assert(int(now),'IH_TURN_UNAVAILABLE')
  local value=old and copy(old) or {x=c:GetX(),y=c:GetY(),turn=now,wonders={}}
  local additions=old and 0 or 1
  local native=assert(c:GetBuildings(),'IH_BUILDINGS_UNAVAILABLE')
  for _,row in ipairs(wonderCatalog)do
   local exists=P.HasBuilding(native,row.Index);assert(type(exists)=='boolean','IH_BUILDING_FACT_UNKNOWN')
   local completion=root.records[row.BuildingType]
   if exists and not value.wonders[row.BuildingType] and not(completion and completion.token==a.token)then
    value.wonders[row.BuildingType]=now;additions=additions+1
   end
  end
  if additions>0 then
   local candidate=copy(root);candidate.reconciled[a.token]=value;candidate.revision=candidate.revision+additions
   local ok,err=pcall(commit,root,candidate)
   if not ok then hold(err,'RECONCILE',pid,f.cityID);error(fault)end
  end
  local stamp={token=a.token,ownerChanges=a.ownerChanges,industryEpoch=a.industryEpoch}
  reconciledThisSession[k]=stamp
  local blocked=prior and prior.blocked
  local restored=false
  if blocked and blocked.token==a.token and blocked.cityID==f.cityID then
   stamp.blocked=blocked
   restored=d.Practice(pid,c,a)~=nil
  end
  if additions>(old and 0 or 1) or restored then
   notify('WONDER_PRACTICE',pid,f.cityID,nil,'WONDER_PRACTICE_RECONCILED')
  end
  if additions>0 then log('INDUSTRY_WONDER_RECONCILED',{owner=pid,readStatus='CURRENT_UNION_RETAINED'},c)end
  return additions>0
 end
 -- Ordinary study eligibility reads only civilization credit, not city display
 -- lists or copied Wonder details. One set over existing bounded receipts.
 function d.Credit(pid)
  assert(d.ready and root and not fault,'IH_HISTORY_UNAVAILABLE')
  assert(P.IsTestPlayer(pid),'IH_OWNER_CHANGED')
  local eras={};local E=0;local known=root.coverage=='COMPLETE'
  for _,r in pairs(root.records)do if r.city.owner==pid then
   if r.era=='UNKNOWN'then known=false elseif not eras[r.era]then eras[r.era]=true;E=E+1 end
  end end
  return {E=E,known=known,revision=root.revision}
 end
 function d.Read(pid,c)
  assert(d.ready and root and not fault,'IH_HISTORY_UNAVAILABLE')
  assert(c and c:GetOwner()==pid and P.IsTestPlayer(pid),'IH_OWNER_CHANGED')
  local result={N=0,E=0,eras={},wonders={},coverage=root.coverage,revision=root.revision,
   cityState='UNKNOWN',eraState=root.coverage=='COMPLETE' and 'KNOWN' or 'UNKNOWN'}
  local ok,a=pcall(shared.CityProgressionStore.HistoricalReference,c)
  if not ok then
   local city=ref(c)
   failure('READ',a,pid,city.cityID,nil,root.revision,'IH_CITY_READ_FAILED')
   result.cityState='FAILED';result.N=nil
  elseif a.founded and a.foundationTurn>=root.startTurn and root.coverage=='COMPLETE'then result.cityState='KNOWN'end
  local reconciled=ok and root.reconciled[a.token]
  local gap=false
  for id,r in pairs(root.records)do
   if r.city.owner==pid then
    if r.era=='UNKNOWN'then result.eraState='UNKNOWN'else result.eras[r.era]=true end
   end
   if ok then
    if r.token==a.token then result.wonders[id]=true
    elseif missing(r,id,a,reconciled)then gap=true end
   end
  end
  if reconciled then
   assert(reconciled.x==c:GetX() and reconciled.y==c:GetY(),'IH_CITY_CHANGED')
   for id in pairs(reconciled.wonders)do result.wonders[id]=true end
   result.cityState='RECONCILED' -- accepted current-facts union; no unseen foreign history claim
  end
  if gap then result.cityState='UNKNOWN'end
  for _ in pairs(result.wonders)do result.N=result.N+1 end
  for _ in pairs(result.eras)do result.E=result.E+1 end
  return result
 end
 -- A report may show a lower bound. Only an actual quote records a blocked
 -- reader, and only its first failed read requests a synchronization.
 function d.Practice(pid,c,scope)
  if not d.ready then return nil end
  local value=d.Read(pid,c)
  local stamp=readiness(scope)
  if value.cityState=='UNKNOWN' or value.cityState=='FAILED'then
   if not stamp.blocked then
    stamp.blocked={token=scope.token,cityID=c:GetID()}
    if value.cityState=='FAILED'then stamp.requested=true end
   end
   return nil
  end
  stamp.blocked=nil;stamp.requested=nil
  return value.N
 end
 local function label(tab,id)
  local row=P.Info(tab,id);local name=row and row.Name or id
  return Locale and Locale.Lookup and Locale.Lookup(name) or name
 end
 function d.Describe(pid,c)
  local ok,value=pcall(d.Read,pid,c)
  if not ok then
   log('INDUSTRY_HISTORY_REPORT',{owner=pid,readStatus='HELD',reason=fault or code(value)},c)
   return '工业历史：暂不可用（'..tostring(fault or code(value))..'）。未推断旧历史。'
    ..(d.coverageHeld==false and '\n保存未确认；请保留日志并恢复本次完成前的存档。' or '')
  end
  log('INDUSTRY_HISTORY_REPORT',{owner=pid,wonderCount=value.N,eraCount=value.E,
   readStatus=value.cityState,eligibilityStatus=value.eraState},c)
  local eras={};for id in pairs(value.eras)do eras[#eras+1]=label('Eras',id)end;table.sort(eras)
  local wonders={};for id in pairs(value.wonders)do wonders[#wonders+1]=label('Buildings',id)end;table.sort(wonders)
  local practice=value.cityState=='FAILED' and '城市身份读取失败'
   or value.N..(value.cityState=='RECONCILED' and '（可靠记录＋本城现存奇观）' or value.cityState=='KNOWN' and '' or '（已确认下限；完整历史未知）')
  return table.concat({'工业历史 / '..tostring(c:GetName()),
   '本城完成奇观 N：'..practice,
   '本文明完成时代 E：'..value.E..(value.eraState=='KNOWN' and '' or '（已确认下限；完整历史未知）'),
   '奇观自身时代：'..(#eras>0 and table.concat(eras,'、') or '无已记录时代'),
   '本城奇观：'..(#wonders>0 and table.concat(wonders,'、') or '无已记录奇观'),
   '覆盖：'..(value.coverage=='COMPLETE' and '从本局开局采集' or '此前历史未采集；没有按零补造'),
   shared.EngineeringStudy and shared.EngineeringStudy.Describe(pid,c) or '研习模块尚未就绪。',
   shared.IndustryWonderEffects and shared.IndustryWonderEffects.Describe(pid,c) or '巨构工程学模块尚未就绪。'},'\n')
 end
 local function hook(name,fn)
  local e=P.Field(Events,name);assert(e and e.Add,'IH_EVENT_UNAVAILABLE');e.Add(fn)
 end
 local ok,err=pcall(function()
  hook('WonderCompleted',completed)
  hook('LoadScreenClose',ensure)
  hook('GameCoreEventPublishComplete',function()if not root and not fault then ensure()end end)
 end)
 if not ok then hold(err,'SUBSCRIBE')else ensure()end
end
