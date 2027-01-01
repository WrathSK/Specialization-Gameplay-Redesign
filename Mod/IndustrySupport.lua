include('SafeCallbacks')
include('RuntimeWork')
include('SampleLifecycle')
include('SpecialistSupport')
include('CarrierSet')
-- B036 IND-001: native per-specialist Food + base Production adjacency.
-- No actual-adjacency fallback, rounding or city-wide multiplication. Crew access is independently audited.
SPCIndustrySupport={}
function SPCIndustrySupport.Start(P,shared,onResult)
 local batch;local defer
 local pending,armed={},{} -- one current reference per affected city, cleared on success/loss/load
 local data={ready=false,busy=false,changes=0,errors={}};shared.IndustrySupport=data
 SPCSampleLifecycle.Reset(data,'industry')
 local function key(pid,cid)return tostring(pid)..':'..tostring(cid)end
 local function reference(c)return SPCCityReference.Key(SPCCityReference.Read(shared,c))end
 local function name(bit) return 'BUILDING_SPC_DEV_INDUSTRY_LV1_'..bit end
 local entries={};for bit=-1,7 do entries[#entries+1]={key=bit,name=name(bit)}end
 local carriersSet=SPCCarrierSet.Define(P,entries,function(key)
  local row=P.Info('Buildings',key);assert(row and row.Index,'B036_DATABASE_MISSING: restart/new test game required');return row.Index
 end,{read='CARRIER_READ_UNKNOWN',write='CARRIER_WRITE_UNCONFIRMED'})
 local health=SPCRuntimeWork.NativeHealth(P,shared,data,carriersSet.Owns,function(scope)defer(scope)end)
 local function validate()carriersSet.Initialize()end
 local function inspect(pid,city,externalBatch)
  return SPCSpecialistSupport.Inspect(P,shared,pid,city,externalBatch or batch or SPCRuntimeWork.New(P,shared),function(kind,d,f,workers,geometry)
  if kind~='INDUSTRY' then return nil end
  local row=assert(P.Info('Districts',d.typeIndex),'INDUSTRY_FACT_INVALID')
  local batch=data.samples[pid];local sample=batch and batch.rows[city:GetID()..':'..d.id]
  assert(sample,'BASE_BACKGROUND_SAMPLE_PENDING')
  assert(sample.reference==SPCSampleLifecycle.AnchorReference(city,d,geometry()),'BASE_BACKGROUND_REFERENCE_PENDING')
  local n=sample.value
  assert(type(n)=='number' and n>=0 and n<=255 and n%1==0,'BASE_ADJACENCY_UNKNOWN_FRACTIONAL_OR_OUT_OF_RANGE')
  return n
  end,true)
 end
 local function carriers(city,n,write)
  local wanted={};for bit=-1,7 do wanted[bit]=n~=nil and (bit==-1 or math.floor(n/2^bit)%2==1)end
  local rows;local removed=false
  if write then rows=carriersSet.ApplySequential(city,wanted,health,function(_,_,adding)
   data.changes=data.changes+1;if not adding then removed=true end
  end)else rows=carriersSet.Observe(city,wanted)end
  local total,food=0,0
  for _,r in ipairs(rows)do if r.present then if r.key==-1 then food=3 else total=total+2^r.key end end end
  if removed and n==nil then P.Count('industry_withdraw')end
  return total,food
 end
 local function startReady()
  if data.ready then return true end
  local store=shared.CityProgressionStore
  if store and store.HistoryStartStatus and store.HistoryStartStatus()=='WAITING'then return false end
  data.ready=true;SPCRuntimeWork.WakeFactOwner(shared,'IndustrySupport');return true
 end
 local function queue(c,wake)
  if not c or not P.IsTestPlayer(c:GetOwner())then return end
  local k=key(c:GetOwner(),c:GetID())
  pending[k]={player=c:GetOwner(),city=c:GetID(),reference=reference(c)}
  if wake then armed[k]=true end
 end
 function data.MarkCity(c)
  data.sampleRevision=(data.sampleRevision or 0)+1;queue(c,true)
 end
 -- Only real incoming causes are retained while a visit is busy. Never retain cities/native handles.
 local deferred,deferredOrder,sampleWork={},{},{}
 defer=function(scope)
  local s=type(scope)=='table' and scope or {};local out={player=s.player,city=s.city,load=s.load==true or nil}
  local tag=tostring(out.player)..':'..tostring(out.city)..':'..tostring(out.load)
  if type(s.transfer)=='table'then
   out.transfer={owner=s.transfer.owner,city=s.transfer.city,oldOwner=s.transfer.oldOwner}
   tag='TRANSFER:'..tostring(out.transfer.owner)..':'..tostring(out.transfer.city)..':'..tostring(out.transfer.oldOwner)
  elseif type(s.plot)=='table'then out.plot={s.plot[1],s.plot[2]};tag='PLOT:'..tostring(out.plot[1])..':'..tostring(out.plot[2])end
  if not deferred[tag]then
   if #deferredOrder>=2048 then data.errors.deferred='INDUSTRY_CAUSE_LIMIT';return end
   deferredOrder[#deferredOrder+1]=tag
  end
  deferred[tag]=out
 end
 local targets=SPCRuntimeWork.NewTargets(P,shared,function(pid,c)
  local k=key(pid,c:GetID());armed[k]=nil -- consume only causes present before this visit
  local before=data.changes;local n=inspect(pid,c)
  SPCSpecialistSupport.Retire(P,c,shared);carriers(c,n,true)
  local id=c:GetID();local k=pid..':'..id;local waiting=pending[k]
  local f=waiting and P.IsTestPlayer(pid) and batch.Facts(pid,c) or {specialization='EXIT'}
  if n~=nil or f.specialization~='NONE' or not waiting or reference(c)~=waiting.reference then if not armed[k]then pending[k]=nil end end
  if onResult and data.changes~=before then pcall(onResult,'INDUSTRY_SUPPORT',{owner=pid,city=id,expected=n or 0,wanted=n~=nil and 'FOOD_3_PLUS_BASE_PRODUCTION' or 'NONE',readStatus='VERIFIED'})end
 end,function(pid,cid,why)data.errors[tostring(pid)..':'..cid]=why;local p=Players[pid];local c=why and P.IsTestPlayer(pid) and p and p:GetCities():FindID(cid);if c then queue(c,false)end end)
 local function audit(scope,taking)
  if P.Observe then P.Observe('audit','IndustrySupport') end
  if data.busy then if not taking then defer(scope)end;P.Count('busy_skip');return false end
  if not startReady()then P.Count('busy_skip');return false end
  local ok,err=pcall(validate);data.errors.definitions=not ok and tostring(err) or nil;if not ok then return false end
  data.busy=true
  local worked,accepted,reason,_,unavailablePlayer=pcall(function()
   batch=SPCRuntimeWork.New(P,shared)
   return targets.Run(scope,taking)
  end)
  data.busy=false;batch=nil
  if not worked then error(accepted,0)end
  return accepted,reason,nil,unavailablePlayer
 end
 function data.Audit(scope)audit(scope,false)end
 function data.AcceptFact(scope)return audit(scope,true)end
 function data.FlushPending(pid,confirmedSample)
  if data.busy or not startReady() then return end
  if not confirmedSample and not next(armed)then return end
  local todo={};for k in pairs(confirmedSample and pending or armed)do
   local v=pending[k];if v and (pid==nil or pid==v.player)then todo[k]=v end
  end
  for k,v in pairs(todo)do
   armed[k]=nil -- consume this cause before any native/reference read or reentry
   local ok,why=pcall(function()
    local player=Players[v.player];local c=player and player:GetCities():FindID(v.city)
    if pending[k]~=v then return end -- a newer cause owns its own reference
    if not c or c:GetOwner()~=v.player then pending[k]=nil;return end
    local now=reference(c)
    if pending[k]~=v then return end
    if now~=v.reference then pending[k]=nil;return end
    data.Audit({player=v.player,city=v.city})
   end)
   if not ok then
    local safe,text=pcall(tostring,why);data.errors[k]=safe and text:sub(1,180)or'INDUSTRY_REFERENCE_UNKNOWN'
   end -- UNKNOWN retains the pending identity, but no publish retry is armed
  end
 end
 local function drainCauses(pid)
  if data.busy or not startReady()then return end
  local samples={};for owner,cause in pairs(sampleWork)do if pid==nil or owner==pid then samples[owner]=cause;sampleWork[owner]=nil end end
  -- Snapshot before visits so a newer reentrant cause survives for the next publication.
  local work,order=deferred,deferredOrder;deferred={};deferredOrder={}
  for owner,cause in pairs(samples)do
   if cause.all then data.Audit({player=owner})
   else for cid in pairs(cause.cities)do data.Audit({player=owner,city=cid})end end
   if cause.recovered then data.FlushPending(owner,true)end
  end
  for _,tag in ipairs(order)do data.Audit(work[tag])end
 end
 function data.BindPermanentWrites()
  if shared.FactChanges then shared.FactChanges.RegisterConsumer('IndustrySupport',function(e)
   local causes=e.causes or {}
   if causes.CAPACITY_CHANGED then
    data.sampleRevision=(data.sampleRevision or 0)+1;defer({player=e.player,city=e.city});return
   end
   if type(e.city)~='number'then return end
   local player=Players[e.player];local c=player and player:GetCities():FindID(e.city)
   if c and c:GetOwner()==e.player then data.MarkCity(c)end
  end,{kinds={'IDENTITY','POTENTIAL','ACTIVE'}})end
 end
 data.ReadBase=inspect
 function data.Receive(pid,params)
  local changed,proof,cities=SPCSampleLifecycle.Receive(P,data,'industry',pid,params,true)
  if changed or proof=='CONFIRMED_RECOVERED'then
   local q=sampleWork[pid]or {cities={}};sampleWork[pid]=q
   if changed and cities==nil then q.all=true end
   for cid in pairs(cities or {})do q.cities[cid]=true end
   if proof=='CONFIRMED_RECOVERED'then q.recovered=true end
   drainCauses(pid)
  elseif proof=='CONFIRMED_UNCHANGED'then data.FlushPending(pid)end
 end
 function data.Describe(pid,city)
  local bg=ExposedMembers.SPC_IndustryBackground
  local ok,n=pcall(inspect,pid,city)
  local valid,p,f=pcall(carriers,city,nil,false)
  return 'P0-B1 Industry ACTIVE1–4 city='..city:GetID()
   ..'\nBASE Production adjacency='..(ok and tostring(n or 'N/A') or 'ERROR '..tostring(n))
   ..'\nPer worker expected='..(ok and n~=nil and ('3F / '..n..'P') or 'NONE')
   ..' carrier='..(valid and (f..'F / '..p..'P') or ('ERROR '..tostring(p)))
   ..'\nbackground='..tostring(bg and bg.state or 'NOT_STARTED')..' pending='..tostring(bg and bg.pending or 0)..' requests='..tostring(bg and bg.requests or 0)
   ..' receive='..tostring(data.receiveErrors and data.receiveErrors[pid] or 'NONE')
   ..'\nchanges='..data.changes..' error='..tostring(data.errors[pid..':'..city:GetID()] or 'NONE')
   ..'\nRead only; verify native specialist yields. Native district yields are additional; retired III Food/Gold upgrade cannot reactivate.'
 end
 local function hook(source,name,fn) local e=P.Field(source,name);if e and e.Add then e.Add(fn) end end
 hook(Events,'LoadScreenClose',function()
  pending={};armed={};deferred={};deferredOrder={};sampleWork={};data.ready=true
  SPCSampleLifecycle.Reset(data,'industry');data.Audit({load=true})
  SPCRuntimeWork.WakeFactOwner(shared,'IndustrySupport')
 end)
 hook(Events,'GameCoreEventPublishComplete',function()drainCauses();data.FlushPending()end)
 -- Shared D owns structure; validated background samples own adjacency changes.
 -- Retain lifecycle/turn safety and the independent no-provider startup fallback.
 for _,n in ipairs({'PlayerTurnActivated','CityTransfered'})do SPCRuntimeWork.TargetHook(P,Events,n,data.Audit)end
 if not shared.DistrictCompleteness then
 hook(GameEvents,'OnDistrictConstructed',function(pid,index,x,y)
  local r=P.Info('Districts',index)
  if not r or P.Family(r.DistrictType)~='INDUSTRY' or not P.IsTestPlayer(pid)then return end
  local district=CityManager.GetDistrictAt(x,y);local c=district and district:GetCity()
  if c and c:GetOwner()==pid and district:GetType()==index then data.MarkCity(c);data.FlushPending(pid)end
 end)
 for _,n in ipairs({'DistrictAddedToMap','DistrictRemovedFromMap','DistrictBuildProgressChanged','DistrictPillaged','DistrictRepaired'})do SPCRuntimeWork.TargetHook(P,Events,n,data.Audit)end
 for _,n in ipairs({'OnDistrictConstructed','OnBuildingConstructed','CityBuilt','OnPillage'})do SPCRuntimeWork.TargetHook(P,GameEvents,n,data.Audit)end
 end
 -- E2 confirmed exit: exact transient IDs owned by this writer; no prefix scan.
 if shared.CityProgressionStore then shared.CityProgressionStore.RegisterExit('IndustrySupport',function(c,loss,ticket,departingCityID)
  -- A deferred attempt resolves its own live target. Capture only the last local key.
  local departed=key(loss.origin.owner,departingCityID)
  local exit=targets.Exit(function(target,record)
   carriersSet.Exit(shared,target,record)
   local foreign=key(target:GetOwner(),target:GetID())
   pending[departed]=nil;armed[departed]=nil
   pending[foreign]=nil;armed[foreign]=nil
  end,'IndustrySupport')
  return exit(c,loss,ticket)
 end)end

 if shared.CityProgressionStore then shared.CityProgressionStore.RegisterReturn('IndustrySupport',function(pid)SPCSampleLifecycle.Reset(data,'industry');data.last={} end)end

end
