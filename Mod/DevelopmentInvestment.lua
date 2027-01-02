include('SafeCallbacks')
include('DevelopmentInvestmentModel')
include('DevelopmentInvestmentCatalog')
include('DevelopmentInvestmentTargets')
include('CommerceModel')
SPCDevelopmentInvestment={ACCESS='BUILDING_SPC_DEVELOPMENT_ACCESS'}
function SPCDevelopmentInvestment.Start(P,shared,trace)
 local M=SPCDevelopmentInvestmentModel;local cp,same=M.Copy,M.Same
 local store=assert(shared.CityProgressionStore,'DEVELOPMENT_STORE_REQUIRED')
 local d={views={},revision=0};shared.DevelopmentInvestment=d
 local function emit(stage,v)if trace then pcall(trace,stage,v)end end
 -- Designed reasons pass through; an uncoded error keeps its raw text in the error log.
 local function code(e)
  local c=tostring(e):match('(DEVELOPMENT_[A-Z0-9_]+)') or tostring(e):match('(STORE_[A-Z0-9_]+)')
  if not c then SPCSafeCallbacks.Record(shared,'DevelopmentInvestment',e)end
  return c or 'DEVELOPMENT_STATE_UNKNOWN'
 end
 local function failure(e,pid,id,phase)
  local reason=code(e);emit('DEVELOPMENT_FAILURE',{owner=pid,city=id,phase=phase,reason=reason});return reason
 end
 local function key(pid,id)return pid..':'..id end
 local function city(pid,id)return Players[pid] and Players[pid]:GetCities():FindID(id)end
 local function title(c)return Locale and Locale.Lookup and Locale.Lookup(c:GetName()) or c:GetName()end
 local function ref(c)
  local h=store.HistoricalReference(c);local r=store.CapitalReference(h.token)
  assert(r.owner==c:GetOwner() and r.cityID==c:GetID() and r.x==c:GetX() and r.y==c:GetY() and r.stage=='ACTIVE','DEVELOPMENT_REFERENCE_CHANGED')
  return {owner=r.owner,cityID=r.cityID,x=r.x,y=r.y,token=r.token,changes=r.changes}
 end
 local catalog=SPCDevelopmentInvestmentCatalog.Build(P)
 local names={SPCDevelopmentInvestment.ACCESS};local effects={}
 for r in assert(P.Field(GameInfo,'SPC_DevelopmentEffects'),'DEVELOPMENT_EFFECTS_UNAVAILABLE')()do
  effects[r.DistrictType]=r.CarrierType;names[#names+1]=r.CarrierType
 end
 table.sort(names)
 local records,occupancy,reservations,dirty,quotes={},{},{},{},{}
 local loaded=false;local indexError;local indexErrors={};local indexArmed={};local startupPending={};local startupArmed={};local busy=false;local openViews={}
 d.startupErrors={}
 local function targetOccupancy(sourceRecords)
  local byTarget={}
  for token,r in pairs(sourceRecords)do for target,c in pairs(r.value.contracts)do if M.Open(c)then
   assert(not byTarget[target] or byTarget[target]==token,'DEVELOPMENT_OCCUPANCY_CONFLICT');byTarget[target]=token
  end end end
  return byTarget
 end
 local function remember(value,r)
  records[r.token]={value=cp(value),reference=cp(r)};occupancy=targetOccupancy(records)
 end
 local function set(c,name,want)
  local b=assert(P.Info('Buildings',name),'DEVELOPMENT_EFFECT_DEFINITION_MISSING')
  local has=P.HasBuilding(c:GetBuildings(),b.Index);assert(type(has)=='boolean','DEVELOPMENT_EFFECT_UNKNOWN')
  if has==want then return false end
  if want then P.CreateBuilding(c:GetBuildQueue(),b.Index)else P.RemoveBuilding(c:GetBuildings(),b.Index)end
  assert(P.HasBuilding(c:GetBuildings(),b.Index)==want,'DEVELOPMENT_EFFECT_UNCONFIRMED');return true
 end
 local function effect(c,domain,reference)
  if domain then assert(effects[domain],'DEVELOPMENT_EFFECT_DEFINITION_MISSING')end
  local changed=0
  for id,name in pairs(effects)do if id~=domain and set(c,name,false)then changed=changed+1 end end
  if domain and set(c,effects[domain],true)then changed=changed+1 end
  if trace and changed>0 then emit('DEVELOPMENT_EFFECTS',{owner=reference.owner,city=reference.cityID,contractDomain=domain,expected=domain and 50 or 0,count=changed})end
 end
 local function publish(pid,id,v)
  local k=key(pid,id);local old=d.views[k];if v then v.revision=old and old.revision or 0 end
  if same(old,v)then return end
  d.revision=d.revision+1;if v then v.revision=d.revision end;d.views[k]=cp(v)
 end
 function d.Mark(pid,id)
  local eligible,_,status=P.IsTestPlayer(pid)
  if not eligible then return false,status end
  dirty[pid]=dirty[pid] or {};if id then dirty[pid][id]=true else dirty[pid].all=true end
  return true
 end
 local function invalidate(pid,id)
  if id then quotes[key(pid,id)]=nil end
  d.Mark(pid,id)
 end
 function d.Audit(scope)
  local pid=scope and scope.player
  if pid==nil then return false end
  local eligible,_,status=P.IsTestPlayer(pid)
  if not eligible then return false,status end
  for k,x in pairs(quotes)do if x.owner==pid then quotes[k]=nil end end
  return d.Mark(pid)
 end
 function d.AcceptFact(event)
  local registry=shared.FactChanges
  if type(event.player)~='number'then return false end
  local receipt=registry.Receipt(event,'REGISTERED')
  local accepted,status=d.Audit({player=event.player})
  if accepted==true then return receipt end
  if status=='INELIGIBLE'then return registry.Receipt(event,'IRRELEVANT','UNSUPPORTED_PLAYER')end
  return false
 end
 function d.SourceChanged(pid,id)
  if indexErrors[pid]then indexArmed[pid]=true end
  if id and startupPending[key(pid,id)]then startupArmed[key(pid,id)]={pid,id}end
  invalidate(pid,id)
 end
 local function money(pid)
  local t=assert(Players[pid] and Players[pid]:GetTreasury(),'DEVELOPMENT_TREASURY_UNKNOWN')
  local n=t:GetGoldBalance();assert(M.Finite(n),'DEVELOPMENT_TREASURY_UNKNOWN');return n,t
 end
 local function state(pid,c)
  local s=store.DevelopmentState(pid,c);return s.value
 end
 local function count(v)local n=0;for _,c in pairs(v and v.contracts or {})do if M.Open(c)then n=n+1 end end;return n end
 local function write(pid,c,old,value,phase,id)
  store.WriteDevelopment(pid,c,old,value,function(point,ok,observed,expected,status,matches)
   -- Only the Store decides whether the saved value matches. Keep the
   -- outcome even when no observer is installed, never the compared records.
   d.lastWriteFailure={owner=pid,city=id,phase=phase,readPoint=point,readable=ok,writeStatus=status,matches=matches}
   emit('DEVELOPMENT_READBACK',{owner=pid,city=id,phase=phase,readPoint=point,
    readStatus=ok and 'READABLE' or 'READ_ERROR',writeStatus=status,savedMatches=ok and matches or false,recordType=ok and type(observed) or 'UNKNOWN'})
  end)
  assert(same(state(pid,c),value),'DEVELOPMENT_WRITE_UNCONFIRMED')
  remember(value,ref(c))
 end
 local function validateReference(r)
  local a=store.CapitalReference(r.token)
  if a.owner~=r.owner or a.changes~=r.changes then return false,nil,'DEVELOPMENT_OWNER_CHANGED'end
  if a.stage=='DESTROYED'then return false,nil,'DEVELOPMENT_CITY_DESTROYED'end
  assert(a.cityID==r.cityID and a.x==r.x and a.y==r.y and a.stage=='ACTIVE','DEVELOPMENT_REFERENCE_UNAVAILABLE')
  local c=assert(city(r.owner,r.cityID),'DEVELOPMENT_CITY_UNKNOWN');assert(same(ref(c),r),'DEVELOPMENT_REFERENCE_CHANGED');return true,c
 end
 local function completed(c,contract)
  local bs=c:GetBuildings()
  for _,b in ipairs(assert(catalog.domains[contract.domain],'DEVELOPMENT_DISTRICT_UNKNOWN'))do
   local has=P.HasBuilding(bs,b.index);assert(type(has)=='boolean','DEVELOPMENT_BUILDING_UNKNOWN')
   if has and not contract.existing[b.id]then return b.id end
  end
 end
 local function reconcileRecord(token,destroyedTarget)
  local tracked=records[token];if not tracked then return end
  local r=store.CapitalReference(token)
  -- Transfer or direct destruction already ended this source's saved contracts.
  -- We still own withdrawal in targets that remain under the original owner.
  if r.stage=='DESTROYED' or r.owner~=tracked.reference.owner or r.changes~=tracked.reference.changes then
   for _,contract in pairs(tracked.value.contracts)do if M.Open(contract)then
    local ok,target=validateReference(contract.target);if ok then effect(target,nil,contract.target)end
    if r.stage=='DESTROYED' and reservations[contract.target.token]==token then reservations[contract.target.token]=nil end
   end end
   records[token]=nil;occupancy=targetOccupancy(records);return
  end
  local source=assert(city(r.owner,r.cityID),'DEVELOPMENT_CITY_UNKNOWN')
  local old=state(r.owner,source);assert(old,'DEVELOPMENT_HISTORY_UNAVAILABLE');local value=cp(old)
  for targetKey,c in pairs(value.contracts)do if M.Open(c) and (not destroyedTarget or targetKey==destroyedTarget)then
   local valid,target,reason=validateReference(c.target)
   if c.source.owner~=r.owner or c.source.changes~=r.changes then
    c.stage='TERMINATED';c.reason='DEVELOPMENT_OWNER_CHANGED'
   elseif not valid then c.stage='TERMINATED';c.reason=reason
   elseif c.stage=='DEBIT_INTENT'then c.stage='TERMINATED';c.reason='DEVELOPMENT_UNUSED_INTENT'
   elseif c.stage=='DEBIT_CALLING'then c.stage='HELD';c.reason='DEVELOPMENT_NATIVE_OUTCOME_UNKNOWN'
   elseif c.stage=='ACTIVE'then
    local b=completed(target,c)
    if b then c.stage='COMPLETED';c.completedBuilding=b;c.completedTurn=Game.GetCurrentGameTurn();c.reason='DEVELOPMENT_BUILDING_COMPLETED'end
   end
   -- Withdrawal is valid even if the following receipt fails; no payment retry.
   if valid and c.stage~='ACTIVE'then effect(target,nil,c.target)end
  end end
  if not same(old,value)then write(r.owner,source,old,value,'RECONCILE_WRITE',r.cityID)
   for _,c in pairs(value.contracts)do if not M.Open(c) and old.contracts[c.target.token].stage~=c.stage then
    emit('DEVELOPMENT_CLOSED',{owner=r.owner,city=r.cityID,targetCity=c.target.cityID,contractID=c.sequence,contractDomain=c.domain,phase=c.stage,reason=c.reason,eventKind=c.completedBuilding})
   end end
  else remember(value,ref(source))end
  for targetKey,c in pairs(value.contracts)do
   if not M.Open(c) and reservations[targetKey]==token then reservations[targetKey]=nil end
  end
  -- A scoped loss cannot reapply or inspect a different target's effect.
  if not destroyedTarget then
   for _,c in pairs(value.contracts)do if c.stage=='ACTIVE'then
    local valid,target=validateReference(c.target);assert(valid,'DEVELOPMENT_OWNER_CHANGED');effect(target,c.domain,c.target)
   end end
  end
  invalidate(r.owner,r.cityID)
 end
 local function reconcileOne(pid,token,destroyedTarget)
  local id=records[token].reference.cityID
  local ok,err=pcall(reconcileRecord,token,destroyedTarget)
  if not ok then
   d.error=failure(err,pid,id,'RECONCILE')
   d.reconcileFailure={owner=pid,city=id,sourceToken=token,targetToken=destroyedTarget,phase='RECONCILE',errorCode=d.error}
   invalidate(pid,id)
  end
 end
 function d.Reconcile(pid,id)
  if busy or not loaded or indexErrors[pid] or not P.IsTestPlayer(pid)then return end
  busy=true
  for token,r in pairs(records)do if r.reference.owner==pid then
   local relevant=id==nil or r.reference.cityID==id
   if not relevant then for _,c in pairs(r.value.contracts)do if M.Open(c) and c.target.cityID==id then relevant=true;break end end end
   if relevant and count(r.value)>0 then reconcileOne(pid,token)end
  end end
  busy=false
 end
 local function startupCity(pid,c)
  local k=key(pid,c:GetID())
  local ok,err=pcall(function()
   if store.Owns(c)then
    local r=ref(c)
    local source=records[occupancy[r.token]]
    local contract=source and source.value.contracts[r.token]
    if not contract or contract.stage~='ACTIVE' or not same(contract.target,r)then effect(c,nil,r)end
   end
  end)
  if ok then startupPending[k]=nil;d.startupErrors[k]=nil;d.Mark(pid,c:GetID())
  else startupPending[k]={pid,c:GetID()};d.startupErrors[k]=failure(err,pid,c:GetID(),'LOAD_CITY')end
  return ok
 end
 local function readIndex(pid)
  local ok,err=pcall(function()
   -- A visit may fail after delivering a source. Publish only a complete index.
   local staged={}
   for token,record in pairs(records)do staged[token]=record end
   store.VisitDevelopment(pid,function(value,r)
    staged[r.token]={value=cp(value),reference=cp(r)}
   end)
   local byTarget=targetOccupancy(staged)
   records,occupancy=staged,byTarget
  end)
  indexErrors[pid]=not ok and code(err) or nil;indexError=nil
  for _,reason in pairs(indexErrors)do indexError=reason;break end
  if not ok then d.error=failure(err,pid,nil,'LOAD_INDEX');return end
  for _,c in Players[pid]:GetCities():Members()do startupCity(pid,c)end
  if loaded then d.Reconcile(pid)end
 end
 local function recoverCity(pid,id)
  local k=key(pid,id);if not startupPending[k]then return end
  local c=city(pid,id)
  if c and c:GetOwner()==pid then if startupCity(pid,c)then d.Reconcile(pid,id)end
  else startupPending[k]=nil;d.startupErrors[k]=nil end
 end
 local function initialize()
  if loaded then return true end
  if store.HistoryStartStatus and store.HistoryStartStatus()=='WAITING'then return false end
  for pid in pairs(Players)do if P.IsTestPlayer(pid)then
   -- Index completeness protects global target occupancy. A carrier/read failure
   -- in one city is a separate local problem and cannot poison that index.
   readIndex(pid)
  end end
  loaded=true
  for pid in pairs(Players)do if P.IsTestPlayer(pid)then d.Reconcile(pid)end end
  return true
 end
 local function sourceFacts(pid,c)
  assert(not startupPending[key(pid,c:GetID())],'DEVELOPMENT_CITY_STARTUP_PENDING')
  local function project(f,workers)
  local r=ref(c);local old=state(pid,c)
  local v={reference=r,token=r.token,identity=f.specialization,potential=f.potential,stage='READY',
   available=(f.specialization=='COMMERCE' and f.potential>=4) or old~=nil,contracts=cp(old and old.contracts or {}),used=count(old),canSign=false}
  if f.specialization~='COMMERCE' then v.reason='DEVELOPMENT_IDENTITY_REQUIRED'
  else
   v.active=f.active
   if f.investmentPending then v.reason='DEVELOPMENT_QUALIFICATION_PENDING'
   elseif f.active~=4 then v.reason='DEVELOPMENT_ACTIVE_IV_REQUIRED'end
  end
  if not v.available then return v,old end
  assert(SPCCommerceModel.IsStandardSpeed(),'DEVELOPMENT_STANDARD_SPEED_ONLY')
  v.balance=money(pid)
  if indexError then v.stage='HELD';v.reason=indexError;return v,old end
  for _,contract in pairs(v.contracts)do if M.Open(contract) and contract.stage~='ACTIVE'then v.stage='HELD';v.reason='DEVELOPMENT_NATIVE_OUTCOME_UNKNOWN';return v,old end end
  if v.reason then return v,old end
  -- Current worker count, independent of Commercialization's yield/network readiness.
  local dc=shared.DistrictCompleteness.ReadFacts(pid,c,r.token)
  assert(dc.validity=='VERIFIED' and dc.availability=='READY' and dc.value,'DEVELOPMENT_WORKERS_UNKNOWN')
  local anchor
  for _,row in ipairs(dc.value.districts)do if f.first and row.id==f.first.districtID and row.type==f.first.type then anchor=row;break end end
  assert(anchor and anchor.complete,'DEVELOPMENT_WORKERS_UNKNOWN')
  if anchor.pillaged then v.workers=0
  else
   v.workers=workers(anchor,function()
    return assert(Map.GetPlotByIndex(anchor.plot),'DEVELOPMENT_WORKERS_UNKNOWN'):GetWorkerCount()
   end)
  end
  v.canSign=v.used<v.workers;v.reason=v.canSign and 'DEVELOPMENT_READY' or 'DEVELOPMENT_CAPACITY_FULL'
  return v,old
  end
  return shared.EffectiveFacts.Inspect(pid,c,project)
 end
 local function nativeTarget(pid,c)
  local reader=assert(ExposedMembers.SPC_DevelopmentRead,'DEVELOPMENT_PRICE_READER_UNAVAILABLE')
  local priceReader=assert(ExposedMembers.SPC_DevelopmentPriceRead,'DEVELOPMENT_PRICE_READER_UNAVAILABLE')
  local out=reader(pid,c:GetID())
  local function current(v,phase)
   -- Freshness and identity only; UI/DevelopmentInvestmentRead asserts its own shape.
   assert(c:GetOwner()==pid and v.phase==phase and v.owner==pid and v.cityID==c:GetID()
    and v.x==c:GetX()and v.y==c:GetY()and v.turn==Game.GetCurrentGameTurn(),'DEVELOPMENT_NATIVE_FACTS_STALE')
  end
  current(out,'ELIGIBILITY')
  local groups,existing,encoded,ids=SPCDevelopmentInvestmentTargets.Candidates(catalog,out)
  local options={}
  if #ids>0 then
   local values=priceReader(pid,c:GetID(),encoded);current(values,'PRICES')
   assert(values.generation==out.generation and values.request==encoded
    and values.owner==out.owner and values.cityID==out.cityID and values.x==out.x and values.y==out.y and values.turn==out.turn,'DEVELOPMENT_NATIVE_FACTS_STALE')
   options=SPCDevelopmentInvestmentTargets.Options(groups,ids,values)
  end
  current(out,'ELIGIBILITY')
  assert(reader==ExposedMembers.SPC_DevelopmentRead and priceReader==ExposedMembers.SPC_DevelopmentPriceRead,'DEVELOPMENT_NATIVE_FACTS_STALE')
  return {options=options,existing=existing} -- original financial quote shape only
 end
 local function snapshot(pid,c,onlyTarget)
  local v,old=sourceFacts(pid,c);local rows={};local internal={owner=pid,options={}}
  v.options=rows
  if not v.canSign then return v,internal end
  -- D0072: a direct domestic route in either direction qualifies (reason codes keep their old names).
  local routes=shared.NetworkBridge.CurrentDomesticPartners(pid,c)
  assert(routes.validity=='VERIFIED','DEVELOPMENT_OUTGOING_PENDING')
  for _,id in ipairs(routes.partners)do if onlyTarget==nil or id==onlyTarget then
   local target=assert(city(pid,id),'DEVELOPMENT_CITY_UNKNOWN')
   local okay,result=pcall(function()
    assert(not startupPending[key(pid,id)],'DEVELOPMENT_TARGET_STARTUP_PENDING')
    local tr=ref(target)
    if occupancy[tr.token] or reservations[tr.token]then return {{targetCity=id,targetName=title(target),reason='DEVELOPMENT_TARGET_OCCUPIED',canSign=false}}end
    local facts=nativeTarget(pid,target);local options={}
    for _,option in ipairs(facts.options)do
     local row={targetCity=id,targetName=title(target),domain=option.domain,building=option.building,price=option.price,tier=option.tier,
      reason=option.reason,candidates=option.count,canSign=false}
     if option.price then
      assert(M.Finite(option.price) and option.price>0 and catalog.buildings[option.building]
       and catalog.buildings[option.building].domain==option.domain and effects[option.domain],'DEVELOPMENT_PRICE_UNAVAILABLE')
      row.cost=option.price*.15;row.canSign=v.balance>=row.cost;row.reason=row.canSign and 'DEVELOPMENT_READY' or 'DEVELOPMENT_GOLD_INSUFFICIENT'
      local q={source=cp(v.reference),target=tr,domain=option.domain,building=option.building,price=option.price,cost=row.cost,
       balance=v.balance,turn=Game.GetCurrentGameTurn(),existing=cp(assert(facts.existing[option.domain],'DEVELOPMENT_BUILDING_UNKNOWN'))}
      internal.options[id..':'..option.domain]={quote=q,old=cp(old)}
     end
     emit('DEVELOPMENT_QUOTE',{owner=pid,city=v.reference.cityID,targetCity=id,contractDomain=option.domain,eventKind=option.building,nativeCost=option.price,principal=row.cost,reason=row.reason,count=option.count})
     options[#options+1]=row
    end
    if #options==0 then options[1]={targetCity=id,targetName=title(target),reason='DEVELOPMENT_NO_BUILDING',canSign=false}end
    return options
   end)
   if okay then for _,row in ipairs(result)do rows[#rows+1]=row end
   else rows[#rows+1]={targetCity=id,targetName=title(target),reason=code(result),canSign=false};failure(result,pid,c:GetID(),'TARGET_QUOTE')end
  end end
  if #rows==0 then v.reason='DEVELOPMENT_NO_OUTGOING'end
  return v,internal
 end
 function d.Refresh(pid,id,withQuotes)
  local c=city(pid,id);if not c then publish(pid,id,nil);quotes[key(pid,id)]=nil;openViews[key(pid,id)]=nil;return end
  local ok,v,q=pcall(function()if withQuotes then return snapshot(pid,c)else return sourceFacts(pid,c)end end)
  if not ok then v={stage='HELD',available=d.views[key(pid,id)] and d.views[key(pid,id)].available or false,canSign=false,reason=failure(v,pid,id,'REFRESH'),options={}}end
  if v.reason=='DEVELOPMENT_OUTGOING_PENDING' and shared.NetworkBridge.InvestmentNotice then
   v.networkNotice=shared.NetworkBridge.InvestmentNotice(pid)
  end
  if withQuotes then quotes[key(pid,id)]=ok and q or nil;openViews[key(pid,id)]=true
  elseif openViews[key(pid,id)]then
   local previous=d.views[key(pid,id)]
   v.options=previous and cp(previous.options) or {};v.quoteStale=quotes[key(pid,id)]==nil
  end
  publish(pid,id,v)
  if ok then local good,err=pcall(set,c,SPCDevelopmentInvestment.ACCESS,v.available==true);if not good then d.error=failure(err,pid,id,'ACCESS')end end
  return cp(d.views[key(pid,id)])
 end
 function d.Request(pid,p)
  local phase='REQUEST';local packet=type(p)=='table' and p or {};local response
  local ok,err=pcall(function()
   assert(P.IsTestPlayer(pid) and type(p)=='table' and type(p.CityID)=='number' and type(p.Token)=='string' and #p.Token<=100,'DEVELOPMENT_REQUEST_INVALID')
   assert(not busy,'DEVELOPMENT_BUSY');assert(initialize(),'DEVELOPMENT_LOADING')
   local c=assert(city(pid,p.CityID),'DEVELOPMENT_CITY_UNKNOWN')
   if indexErrors[pid]then readIndex(pid)end
   recoverCity(pid,p.CityID)
   for _,tracked in pairs(records)do if tracked.reference.owner==pid and tracked.reference.cityID==p.CityID then
    for _,contract in pairs(tracked.value.contracts)do if M.Open(contract)then recoverCity(pid,contract.target.cityID)end end
   end end
   if p.Action=='DEVELOPMENT_OPEN' or p.Action=='DEVELOPMENT_REFRESH'then response=d.Refresh(pid,p.CityID,true);return end
   assert(p.Action=='DEVELOPMENT_CONFIRM' and type(p.TargetCity)=='number' and type(p.Domain)=='string','DEVELOPMENT_REQUEST_INVALID')
   local k=key(pid,p.CityID);local view=d.views[k];local cached=quotes[k]
   assert(view and cached and view.revision==p.Revision and view.token==p.CityToken and view.canSign,'DEVELOPMENT_QUOTE_STALE')
   local chosen=p.TargetCity..':'..p.Domain;local old=cached.options[chosen];assert(old,'DEVELOPMENT_QUOTE_STALE')
   -- One fresh confirmation snapshot; no UI-supplied amounts or production conversion.
   phase='REVALIDATE';local current,new=snapshot(pid,c,p.TargetCity);local confirmed=new.options[chosen]
   assert(current.canSign and confirmed and same(old,confirmed),'DEVELOPMENT_QUOTE_STALE')
   local q=confirmed.quote;assert(q.balance>=q.cost and q.cost>0,'DEVELOPMENT_GOLD_INSUFFICIENT')
   assert(not occupancy[q.target.token] and not reservations[q.target.token],'DEVELOPMENT_TARGET_OCCUPIED')
   reservations[q.target.token]=q.source.token -- session-only unknown-outcome reservation
   local value=M.Begin(confirmed.old,q,p.Token);local calling=cp(value);calling.contracts[q.target.token].stage='DEBIT_CALLING'
   busy=true
   local applied,why=pcall(function()
    phase='DEBIT_INTENT_WRITE';write(pid,c,confirmed.old,value,phase,p.CityID)
    phase='DEBIT_CALLING_WRITE';write(pid,c,value,calling,phase,p.CityID)
    phase='NATIVE_DEBIT'
    local before,t=money(pid);assert(before==q.balance,'DEVELOPMENT_TREASURY_CHANGED')
    assert(validateReference(q.source) and validateReference(q.target),'DEVELOPMENT_OWNER_CHANGED')
    local called=pcall(function()t:ChangeGoldBalance(-q.cost)end)
    local readable,after=pcall(money,pid);local actual=readable and after-before or nil
    local accepted=called and readable and M.MoneyMatches(before,-q.cost,after)
    -- Last attempted debit is evidence only. The contract stage and saved
    -- receipt remain the exclusive authority on replay.
    d.lastDebit={owner=pid,city=p.CityID,target=p.TargetCity,domain=p.Domain,called=called,readable=readable,
     before=before,requested=-q.cost,actual=actual,accepted=accepted}
    emit('DEVELOPMENT_MONEY',{owner=pid,city=p.CityID,targetCity=p.TargetCity,contractDomain=p.Domain,
     principal=q.cost,nativeCost=q.price,balanceBefore=before,balanceAfter=readable and after or nil,requestedDelta=-q.cost,actualDelta=actual,
     moneyError=actual and actual+q.cost or nil,moneyTolerance=M.MONEY_TOLERANCE,moneyAccepted=accepted,phase=phase,
     submitStatus=called and 'RETURNED' or 'THREW',readStatus=readable and 'READABLE' or 'UNKNOWN'})
    assert(accepted,'DEVELOPMENT_MONEY_UNCONFIRMED')
    assert(validateReference(q.source) and validateReference(q.target),'DEVELOPMENT_OWNER_CHANGED')
    local active=M.Activate(calling,q.target.token,after)
    phase='ACTIVE_RECEIPT_WRITE';write(pid,c,calling,active,phase,p.CityID);reservations[q.target.token]=nil
    phase='EFFECT_APPLY';local target=assert(city(pid,p.TargetCity),'DEVELOPMENT_CITY_UNKNOWN');effect(target,q.domain,q.target)
    emit('DEVELOPMENT_SIGNED',{owner=pid,city=p.CityID,targetCity=p.TargetCity,contractID=active.sequence,contractDomain=p.Domain,
     eventKind=q.building,nativeCost=q.price,principal=q.cost,actualDelta=actual,phase='ACTIVE'})
   end)
   busy=false;assert(applied,why)
   d.Reconcile(pid,p.TargetCity);invalidate(pid,p.CityID);response=d.Refresh(pid,p.CityID,true)
  end)
  if not ok then err=failure(err,pid,packet.CityID,phase)
   if type(packet.CityID)=='number' and P.IsTestPlayer(pid)then pcall(function()response=d.Refresh(pid,packet.CityID,true)end)end
  end
  d.lastRequest={owner=pid,city=packet.CityID,token=packet.Token,accepted=ok,reason=ok and response and response.reason or err,phase=phase}
  emit('DEVELOPMENT_REQUEST',{owner=pid,city=packet.CityID,targetCity=packet.TargetCity,requestAction=packet.Action,requestAccepted=ok,reason=d.lastRequest.reason,phase=phase})
  return ok,ok and nil or err
 end
 function d.Describe(pid,c)
  local v=d.views[key(pid,c:GetID())]
  return '发展投资｜'..title(c)..'\n入口：城市生产列表 → 发展投资。\n'..(v and v.workers and ('已占用 '..v.used..' / 当前名额 '..v.workers) or '未读取专家名额。')
 end
 local function flush()
  if busy or not initialize()then return end
  local retryIndex=indexArmed;indexArmed={}
  for pid in pairs(retryIndex)do if indexErrors[pid]then readIndex(pid)end end
  local armed=startupArmed;startupArmed={}
  for _,pair in pairs(armed)do recoverCity(pair[1],pair[2])end
  local todo=dirty;dirty={}
  for pid,changes in pairs(todo)do
   local ids={};for k,v in pairs(shared.Commerce and shared.Commerce.views or {})do local id=tonumber(k:match(':(%d+)$'))
    if k:match('^(%d+):')==tostring(pid) and (changes.all or changes[id])then ids[id]=true end
   end
   for _,r in pairs(records)do if r.reference.owner==pid and (changes.all or changes[r.reference.cityID])then ids[r.reference.cityID]=true end end
   for id in pairs(changes)do if type(id)=='number'then ids[id]=true end end
   for id in pairs(ids)do d.Refresh(pid,id,false)end
  end
 end
 local function building(pid,id,bid)
  local b=P.Info('Buildings',bid);if not b or not catalog.buildings[b.BuildingType] or not P.IsTestPlayer(pid)then return end
  if busy then d.Mark(pid,id);return end
  d.Reconcile(pid,id)
  for k,x in pairs(quotes)do if x.owner==pid then for _,r in pairs(x.options)do if r.quote.target.cityID==id then quotes[k]=nil;d.Mark(pid,r.quote.source.cityID);break end end end end
 end
 local function hook(source,event,fn)local e=P.Field(source,event);if e and e.Add then e.Add(fn)end end
 hook(Events,'LoadScreenClose',flush)
 hook(Events,'GameCoreEventPublishComplete',flush)
 hook(Events,'PlayerTurnActivated',function(pid)if P.IsTestPlayer(pid)then initialize();d.Reconcile(pid);d.Mark(pid);flush()end end)
 for _,n in ipairs({'BuildingConstructed','OnBuildingConstructed'})do hook(GameEvents,n,building)end
 hook(Events,'BuildingAddedToMap',function(x,y,bid,pid)
  local b=P.Info('Buildings',bid);if not b or not catalog.buildings[b.BuildingType] or not P.IsTestPlayer(pid)then return end
  local district=CityManager.GetDistrictAt and CityManager.GetDistrictAt(x,y)
  local c=district and district:GetCity() or CityManager.GetCityAt(x,y)
  if c and c:GetOwner()==pid then building(pid,c:GetID(),bid)end
 end)
 hook(Events,'CityTransfered',function(newOwner,newID,oldOwner)
  if type(oldOwner)=='number' and P.IsTestPlayer(oldOwner)then d.Reconcile(oldOwner);d.Audit({player=oldOwner})end
 end)
 for _,n in ipairs({'TreasuryChanged','PlayerTreasuryChanged','PlayerGoldChanged'})do hook(Events,n,function(pid)d.Audit({player=pid})end)end
 store.RegisterExit('DevelopmentInvestment',function(c,loss,_,departingCityID)
  store.RemoveOwned(c,loss,names)
  local k=key(loss.origin.owner,departingCityID);startupPending[k]=nil;startupArmed[k]=nil;d.startupErrors[k]=nil
  d.Mark(loss.origin.owner)
 end)
 store.RegisterReturn('DevelopmentInvestment',function(pid,c)d.SourceChanged(pid,c:GetID())end)
 store.RegisterDestruction('DevelopmentInvestment',function(pid,id,token)
  local k=key(pid,id)
  startupPending[k]=nil;startupArmed[k]=nil;d.startupErrors[k]=nil
  quotes[k]=nil;openViews[k]=nil;publish(pid,id,nil)
  -- The load pass rebuilds both indexes before its own reconciliation.
  if busy or not loaded or indexErrors[pid]then return end
  busy=true
  local source=occupancy[token]
  if records[token]then reconcileOne(pid,token)end
  if source then reconcileOne(pid,source,token)end
  busy=false
 end)
 shared.FactChanges.RegisterConsumer('DevelopmentInvestment',function(e)d.SourceChanged(e.player,e.city)end,{kinds={'IDENTITY','POTENTIAL','ACTIVE','HISTORY'},topics={'DEVELOPMENT_RECOVERY'}})
 return d
end
