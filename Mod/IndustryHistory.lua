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
   assert(type(r.token)=='string' and r.token:match('^DEV%-B013%-P%d+%-%d+$'),'IH_TOKEN_INVALID')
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
  fault=stage=='BIND' and 'IH_CITY_BINDING_FAILED' or code(err);d.ready=false;d.error=fault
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
 -- Emit only after authoritative readback. A throw can occur on either
 -- side of enqueue. Keep the committed receipt and never replay the event.
 local function notify(topic,pid,id,building,cause)
  local revision=root.revision
  local ok,err=pcall(shared.FactChanges.Emit,{owner=pid,cityID=id,kinds={'HISTORY'},
   topic=topic,cause=cause,revision=revision})
  if not ok then failure(topic,err,pid,id,building,revision,'IH_NOTIFICATION_UNCONFIRMED')end
  return ok
 end
 local function commitCompletion(id,q,token)
  local nextValue=copy(root)
  nextValue.records[id]={kind='WONDER_COMPLETED',turn=q.turn,era=q.era,city=copy(q.city),x=q.x,y=q.y,token=token}
  nextValue.revision=nextValue.revision+1
  commit(root,nextValue)
  local sent=notify('WONDER_CREDIT',q.owner,q.cityID,q.index,'WONDER_CREDIT_COMMITTED')
  log('INDUSTRY_WONDER_RECORDED',{owner=q.owner,city=q.cityID,wonderType=id,wonderEra=q.era,
   reason=not sent and 'IH_NOTIFICATION_UNCONFIRMED' or nil,readStatus='BOUND'})
 end
 local function completed(x,y,buildingIndex,owner,cityID)
  if not P.IsTestPlayer(owner) or fault then return end
  local stage='COMPLETION'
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
    local id,q=queue[i].id,queue[i].event
    owner,cityID,buildingIndex=q.owner,q.cityID,q.index
    if root.records[id]then
     log('INDUSTRY_WONDER_DUPLICATE',{owner=owner,city=cityID,wonderType=id,readStatus='RETAINED_ORIGINAL'})
    else
     local current=CityManager.GetCity(owner,cityID)
     assert(current and same(ref(current),q.city),'IH_CITY_CHANGED')
     stage='BIND'
     local token=shared.CityProgressionStore.HistoricalReference(current).token
     stage='COMPLETION'
     commitCompletion(id,q,token)
    end
    i=i+1
   end
   queue={};queued={};busy=false
  end)
  if not ok then busy=false;queue={};queued={};hold(err,stage,owner,cityID,buildingIndex)end
 end
 -- Called only by the existing lawful Industry initialize/return path. A local
 -- scan adds presently verifiable city experience; it cannot manufacture E credit.
 local wonderCatalog
 local reconciledThisSession={}
 local function knownFromFounding(a)
  return a.founded and a.foundationTurn>=root.startTurn and root.coverage=='COMPLETE'
 end
 function d.NeedsReconcile(c)
  if not d.ready then return false end
  local a=shared.CityProgressionStore.IndustryHistoryStamp(c)
  local old=reconciledThisSession[a.token]
  return not old or old.ownerChanges~=a.ownerChanges or old.industryEpoch~=a.industryEpoch
 end
 function d.Reconcile(pid,c)
  assert(d.ready and root and not fault,'IH_HISTORY_UNAVAILABLE')
  assert(not busy,'IH_COMPLETION_IN_PROGRESS')
  assert(c and c:GetOwner()==pid and P.IsTestPlayer(pid),'IH_OWNER_CHANGED')
  local f=shared.EffectiveFacts.Read(pid,c);assert(f.specialization=='INDUSTRY','IH_INDUSTRY_REQUIRED')
  local a=shared.CityProgressionStore.IndustryHistoryStamp(c)
  assert(a.token==f.token,'IH_CITY_CHANGED')
  reconciledThisSession[a.token]=nil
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
  if old then assert(old.x==a.x and old.y==a.y,'IH_CITY_CHANGED')end
  local now=Game.GetCurrentGameTurn();assert(int(now),'IH_TURN_UNAVAILABLE')
  local value=old and copy(old) or {x=a.x,y=a.y,turn=now,wonders={}}
  local newWonders=0
  local native=assert(c:GetBuildings(),'IH_BUILDINGS_UNAVAILABLE')
  for _,row in ipairs(wonderCatalog)do
   local exists=P.HasBuilding(native,row.Index);assert(type(exists)=='boolean','IH_BUILDING_FACT_UNKNOWN')
   local completion=root.records[row.BuildingType]
   if exists and not value.wonders[row.BuildingType] and not(completion and completion.token==a.token)then
    value.wonders[row.BuildingType]=now;newWonders=newWonders+1
   end
  end
  local additions=newWonders+(old and 0 or 1)
  if additions>0 then
   local candidate=copy(root);candidate.reconciled[a.token]=value;candidate.revision=candidate.revision+additions
   local ok,err=pcall(commit,root,candidate)
   if not ok then hold(err,'RECONCILE',pid,f.cityID);error(fault)end
  end
  reconciledThisSession[a.token]={ownerChanges=a.ownerChanges,industryEpoch=a.industryEpoch}
  -- A first, empty union can establish a previously unknown price basis.
  if newWonders>0 or (not old and not knownFromFounding(a))then
   notify('WONDER_PRACTICE',pid,f.cityID,nil,'WONDER_PRACTICE_RECONCILED')
  end
  if additions>0 then log('INDUSTRY_WONDER_RECONCILED',{owner=pid,readStatus='CURRENT_UNION_RETAINED'},c)end
  return additions>0
 end
 -- Ordinary study eligibility reads only civilization credit, not city display
 -- lists or copied Wonder details. One set over existing bounded receipts.
 local function credit(pid)
  local eras={};local E=0;local known=root.coverage=='COMPLETE'
  for _,r in pairs(root.records)do if r.city.owner==pid then
   if r.era=='UNKNOWN'then known=false elseif not eras[r.era]then eras[r.era]=true;E=E+1 end
  end end
  return E,known,eras
 end
 function d.Credit(pid)
  assert(d.ready and root and not fault,'IH_HISTORY_UNAVAILABLE')
  assert(P.IsTestPlayer(pid),'IH_OWNER_CHANGED')
  local E,known=credit(pid)
  return {E=E,known=known,revision=root.revision}
 end
 local function cityPractice(a)
  local reconciled=root.reconciled[a.token]
  local state=knownFromFounding(a) and 'KNOWN' or 'UNKNOWN'
  local wonders={}
  for id,r in pairs(root.records)do if r.token==a.token then wonders[id]=true end end
  if reconciled then
   assert(reconciled.x==a.x and reconciled.y==a.y,'IH_CITY_CHANGED')
   for id in pairs(reconciled.wonders)do wonders[id]=true end
   state='RECONCILED'
  end
  local N=0;for _ in pairs(wonders)do N=N+1 end
  return N,state,wonders
 end
 function d.Read(pid,c)
  assert(d.ready and root and not fault,'IH_HISTORY_UNAVAILABLE')
  assert(c and c:GetOwner()==pid and P.IsTestPlayer(pid),'IH_OWNER_CHANGED')
  local N,state,wonders=cityPractice(shared.CityProgressionStore.HistoricalReference(c))
  local E,known,eras=credit(pid)
  return {N=N,E=E,eras=eras,wonders=wonders,coverage=root.coverage,revision=root.revision,
   cityState=state,eraState=known and 'KNOWN' or 'UNKNOWN'}
 end
 -- Crew already resolved this order's city through the Store.
 function d.Practice(a)
  if not d.ready then return nil end
  local N,state=cityPractice(a)
  if state=='UNKNOWN'then return nil end
  return N
 end
 local function label(tab,id)
  local row=P.Info(tab,id);local name=row and row.Name or id
  return Locale and Locale.Lookup and Locale.Lookup(name) or name
 end
 function d.Describe(pid,c)
  local ok,value=pcall(d.Read,pid,c)
  if not ok then
   if d.ready then
    failure('READ',value,pid,c:GetID(),nil,root.revision,'IH_CITY_READ_FAILED')
    log('INDUSTRY_HISTORY_REPORT',{owner=pid,readStatus='FAILED',reason='IH_CITY_READ_FAILED'},c)
    return '工业历史：城市身份读取失败。'
   end
   log('INDUSTRY_HISTORY_REPORT',{owner=pid,readStatus='HELD',reason=fault or code(value)},c)
   return '工业历史：暂不可用（'..tostring(fault or code(value))..'）。未推断旧历史。'
    ..(d.coverageHeld==false and '\n保存未确认；请保留日志并恢复本次完成前的存档。' or '')
  end
  log('INDUSTRY_HISTORY_REPORT',{owner=pid,wonderCount=value.N,eraCount=value.E,
   readStatus=value.cityState,eligibilityStatus=value.eraState},c)
  local eras={};for id in pairs(value.eras)do eras[#eras+1]=label('Eras',id)end;table.sort(eras)
  local wonders={};for id in pairs(value.wonders)do wonders[#wonders+1]=label('Buildings',id)end;table.sort(wonders)
  local practice=value.N..(value.cityState=='RECONCILED' and '（可靠记录＋本城现存奇观）' or value.cityState=='KNOWN' and '' or '（已确认下限；完整历史未知）')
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
