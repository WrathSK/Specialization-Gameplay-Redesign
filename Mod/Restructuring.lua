include('SafeCallbacks')
-- B249 event-driven startup; B247 team admission and transaction rules retained.
include('RestructuringModel')
SPCRestructuring={ACCESS='BUILDING_SPC_RESTRUCTURING_ACCESS',DISRUPTION='BUILDING_SPC_REALLOCATING'}
function SPCRestructuring.Start(P,shared,onResult)
 local M=SPCRestructuringModel;local S=SPCRestructuring;local cp=M.Copy;local store=assert(shared.CityProgressionStore)
 local d={views={},errors={},ready=false};shared.Restructuring=d
 local busy=false;local births,completed,dirty={},{},{};local plans={}
 local recovery,cleanupErrors={},{};local initializationStamp
 local function key(pid,id)return pid..':'..id end
 local function city(pid,id)return Players[pid] and Players[pid]:GetCities():FindID(id)end
 local function ref(c)return {owner=c:GetOwner(),cityID=c:GetID(),x=c:GetX(),y=c:GetY()}end
 local function carrierStamp(a,token)return store.CarrierReferenceStamp(a.owner,a.cityID,a.x,a.y,token)end
 -- Designed reasons pass through (own REST_ codes or another module's PREFIX_CODE);
 -- an uncoded error keeps its raw text in the error log.
 local function code(e,operation)
  local c=tostring(e):match('(REST_[A-Z_]+)') or tostring(e):match('([A-Z][A-Z0-9]*_[A-Z0-9_]+)')
  if operation or not c then SPCSafeCallbacks.Record(shared,operation or 'Restructuring',e)end
  return c or 'REST_READ_FAILED'
 end
 local function project(stage,pid,c,s,reason,settled)
  onResult(stage,{owner=pid,city=c and c:GetID(),phase=settled and 'SETTLED' or s and s.phase,
   teamKey=s and s.team and s.team.uid,taskStart=s and s.started,taskDue=s and s.started and s.started+5,
   expected=s and s.potential,previous=s and s.previous,mode=settled and s.configuration.kind or s and s.identity,reason=reason or 'OK'})
 end
 local function log(stage,pid,c,s,reason,settled)
  if onResult then pcall(project,stage,pid,c,s,reason,settled)end
 end
 local function unit(pid,id)
  local u=Players[pid] and Players[pid]:GetUnits():FindID(id);local row=u and P.Info('Units',u:GetType())
  assert(u and u:GetOwner()==pid and row and row.UnitType==M.UNIT,'REST_TEAM_UNAVAILABLE');return u
 end
 -- Event filter: nil = removed or confirmed other unit type. Lookup faults and
 -- malformed results propagate instead of looking like an unrelated unit.
 local function teamUnit(pid,id)
  local u=Players[pid]:GetUnits():FindID(id);if u==nil then return nil end
  local row=assert(P.Info('Units',u:GetType()),'REST_UNIT_TYPE_UNKNOWN')
  if row.UnitType~=M.UNIT then return nil end
  assert(u:GetOwner()==pid,'REST_TEAM_OWNER_MISMATCH');return u
 end
 local function binding(u)
  local b=u:GetProperty(M.UNIT_KEY)
  assert(type(b)=='table' and b.version==1 and b.owner==u:GetOwner() and b.id==u:GetID() and type(b.uid)=='string'
   and type(b.source)=='table' and type(b.source.token)=='string','REST_TRAINING_UNCONFIRMED')
  return cp(b)
 end
 local function writeUnit(u,old,value)
  assert(M.Same(u:GetProperty(M.UNIT_KEY),old),'REST_TEAM_STALE');P.SetProperty(u,M.UNIT_KEY,cp(value))
  assert(M.Same(u:GetProperty(M.UNIT_KEY),value),'REST_TEAM_WRITE_UNCONFIRMED')
 end
 local function marker(c,name,wanted)
  local row=assert(P.Info('Buildings',name),'REST_MARKER_MISSING');local b=c:GetBuildings();local has=P.HasBuilding(b,row.Index)
  assert(type(has)=='boolean','REST_MARKER_UNKNOWN')
  if has~=wanted then
   if wanted then P.CreateBuilding(c:GetBuildQueue(),row.Index)else P.RemoveBuilding(b,row.Index)end
   assert(P.HasBuilding(b,row.Index)==wanted,'REST_MARKER_WRITE_UNCONFIRMED')
  end
 end
 local function requireCurrent(c,a,token,stamp)
  assert(M.Same(ref(c),a) and carrierStamp(a,token)==stamp,'REST_SYNC_REFERENCE_CHANGED')
 end
 local function finishDisruption(c,a,token)
  assert(M.Same(ref(c),a),'REST_SYNC_REFERENCE_CHANGED')
  local stamp=assert(carrierStamp(a,token),'REST_SYNC_REFERENCE_UNCONFIRMED')
  local ok,err=pcall(marker,c,S.DISRUPTION,false)
  requireCurrent(c,a,token,stamp)
  local k=key(a.x,a.y)
  if not ok then cleanupErrors[k]={stamp=stamp,reason=code(err)};error(err,0)end
  cleanupErrors[k]=nil
  return stamp
 end
 -- Diagnostic only. The Store supplies the current identity witness.
 function d.ConfigurationCleanupError(x,y,stamp)
  local row=cleanupErrors[key(x,y)]
  if row and row.stamp==stamp then return row.reason end
 end
 local function standard()assert(SPCCommerceModel.IsStandardSpeed(),'REST_STANDARD_SPEED_ONLY')end
 local function place(pid,u)
  -- One player's existing district collection; no world scan or cached native object.
  local found
  for _,district in Players[pid]:GetDistricts():Members()do
   if district:GetX()==u:GetX() and district:GetY()==u:GetY() then
    local c=district:GetCity();local row=P.Info('Districts',district:GetType())
    if c and c:GetOwner()==pid and row then
     local kind=P.Family(row.DistrictType)
     if M.Kinds[kind] then
      assert(not found,'REST_SITE_AMBIGUOUS');assert(district:IsComplete() and not district:IsPillaged(),'REST_SITE_NOT_OPERATIONAL')
      found={city=c,kind=kind,first={districtID=district:GetID(),type=row.DistrictType,turn=Game.GetCurrentGameTurn()}}
     end
    end
   end
  end
  return assert(found,'REST_MOVE_TO_SPECIALTY_DISTRICT')
 end
 local function target(pid,b)
  local a=assert(b.target,'REST_TARGET_UNBOUND');local c=CityManager.GetCityAt(a.x,a.y)
  assert(c and M.Same(ref(c),a.reference),'REST_TARGET_OWNER_CHANGED')
  assert(store.HistoricalReference(c).token==a.token,'REST_TARGET_IDENTITY_CHANGED');return c
 end
 local function teamRef(b)return {owner=b.owner,id=b.id,uid=b.uid}end
 local function inspect(pid,id)
  standard();local u=unit(pid,id);local b=binding(u)
  local v={owner=pid,unit=id,x=u:GetX(),y=u:GetY(),turn=Game.GetCurrentGameTurn(),legal=false,uid=b.uid,sourceCity=b.source.cityID}
  if b.target then
   local c=target(pid,b);local s=assert(store.RestructuringState(pid,c),'REST_RECORD_MISSING')
   assert(M.Same(s.team,teamRef(b)),'REST_BOUND_TEAM_CHANGED')
   v.city=c:GetID();v.cityName=c:GetName();v.phase=s.phase;v.remaining=math.max(0,s.started+5-v.turn);v.potential=s.potential;v.previous=s.previous
   assert(s.phase=='REALLOCATING','REST_PENDING_REVIEW');v.action='CONFIGURE'
   local p=place(pid,u);assert(p.city:GetID()==c:GetID() and M.Same(ref(p.city),ref(c)),'REST_SAME_CITY_REQUIRED')
   assert(p.kind~=s.previous,'REST_DIFFERENT_IDENTITY_REQUIRED');v.kind=p.kind;v.first=p.first
   assert(v.remaining==0,'REST_FIVE_FULL_TURNS_REQUIRED');v.legal=true
  else
   local p=place(pid,u);local c=p.city;local f=shared.EffectiveFacts.Read(pid,c)
   assert(f.specialization==p.kind and f.first and f.first.districtID==p.first.districtID,'REST_CURRENT_SPECIALTY_DISTRICT_REQUIRED')
   assert(f.potential>=2 and not f.investmentPending,'REST_POTENTIAL_TWO_REQUIRED')
   local s=store.RestructuringState(pid,c);assert(not s or s.phase=='SETTLED','REST_ALREADY_ACTIVE')
   v.city=c:GetID();v.cityName=c:GetName();v.action='LIQUIDATE';v.potential=f.potential-1;v.previous=f.specialization;v.first=p.first;v.legal=true
  end
  return v
 end
 function d.Read(pid,id)
  local ok,v=pcall(inspect,pid,id)
  if not ok then
   v={owner=pid,unit=id,legal=false,reason=code(v),turn=Game.GetCurrentGameTurn()}
   -- Preserve only independently read transaction labels, never eligibility.
   local good,u=pcall(unit,pid,id)
   if good then
    v.x=u:GetX();v.y=u:GetY()
    local b=u:GetProperty(M.UNIT_KEY)
    if b and b.target then
     local known,c=pcall(target,pid,b)
     if known then
      local read,s=pcall(store.RestructuringState,pid,c)
      if read and s then v.city=c:GetID();v.cityName=c:GetName();v.phase=s.phase;v.remaining=math.max(0,s.started+5-v.turn);v.potential=s.potential;v.action='CONFIGURE'end
     end
    else v.action='LIQUIDATE'end
   end
  end
  local plan=plans[key(pid,id)]
  if plan and (not v.legal or not M.Same(plan.view,v))then plans[key(pid,id)]=nil;plan=nil end
  if plan then v=cp(v);v.prepared=plan.token end
  d.views[key(pid,id)]=cp(v);ExposedMembers.SPC_RestructuringViews=d.views;return v
 end
 local function mark(pid,id)
  if not P.IsTestPlayer(pid)then return end
  dirty[pid]=dirty[pid] or {};dirty[pid][id or 'all']=true
 end
 local function initialization(stage,reason,status)
  if not onResult then return end
  local stamp=stage..':'..reason
  if initializationStamp==stamp then return end;initializationStamp=stamp
  pcall(onResult,stage,{reason=reason,storeStatus=status,ready=d.ready})
 end
 local function initialize(cause)
  if d.ready then return true end
  local status
  local ok,seed=pcall(function()
   status=store.HistoryStartStatus()
   if status=='WAITING' or status=='HELD'then return false end
   assert(status=='FRESH' or status=='EXISTING','REST_STORE_STATUS_UNKNOWN')
   for _,name in ipairs({S.ACCESS,S.DISRUPTION})do assert(P.Info('Buildings',name),'REST_MARKER_MISSING')end
   local found=false;local cities={}
   -- One supported-player snapshot per Gameplay context, not a polling scan.
   for pid,p in pairs(Players)do if P.IsTestPlayer(pid)then
    found=true;local list=assert(p:GetCities(),'REST_CITIES_UNAVAILABLE')
    for _,c in list:Members()do if c:GetOwner()==pid and store.Owns(c)then cities[#cities+1]=ref(c)end end
   end end
   assert(found,'REST_PLAYER_UNAVAILABLE');return cities
  end)
  if not ok then
   initialization('REST_INIT_HELD',code(seed,'Restructuring.Init'),status);return false
  end
  if not seed then initialization('REST_INIT_WAIT','REST_STORE_'..status,status);return false end
  for _,r in ipairs(seed)do recovery[key(r.owner,r.cityID)]=r;mark(r.owner,r.cityID)end
  d.ready=true;initialization('REST_INIT_READY',cause or 'FLUSH',status);return true
 end
 -- UI publication follows own-state synchronization; effect edges are declared centrally.
 function d.Publish(pid,c)
  ExposedMembers.SPC_RuntimeUIRevision=(ExposedMembers.SPC_RuntimeUIRevision or 0)+1
 end
 local function sync(pid,c,recover,request)
  local f=shared.EffectiveFacts.Read(pid,c);local a,stamp
  if request then
   a=ref(c)
   if request.reference and table.concat({a.owner,a.cityID,a.x,a.y,f.token or ''},':')~=request.reference then return 'IRRELEVANT'end
   stamp=assert(carrierStamp(a,f.token),'REST_SYNC_REFERENCE_UNCONFIRMED')
  end
  local s=store.RestructuringState(pid,c)
  if request then requireCurrent(c,a,f.token,stamp)end
  local wanted=SPCCommerceModel.IsStandardSpeed() and f.specialization=='COMMERCE' and f.active==4 and not f.investmentPending
  marker(c,S.ACCESS,wanted)
  if onResult then pcall(onResult,'REST_ACCESS',{owner=pid,city=f.cityID,mode=f.specialization,
   expected=f.active,count=f.potential,wanted=wanted,markerPresent=wanted,ready=d.ready})end
  local disrupted=s and (s.phase=='REALLOCATING' or s.phase=='CONSUMING') or false
  if request then requireCurrent(c,a,f.token,stamp)end
  if s and s.phase=='SETTLED' then
   finishDisruption(c,a or ref(c),f.token)
   return true
  end
  marker(c,S.DISRUPTION,disrupted)
  if recover and s and s.phase=='CONSUMING' then
   -- Intent alone is not a consumed receipt. Never guess from an absent unit.
   if s.consumed==true then
    store.FinishRestructuring(pid,c,s.team);stamp=finishDisruption(c,a or ref(c),f.token)
    log('REST_RECOVERED_CONFIGURATION',pid,c,s,nil,true)
   else log('REST_RECOVERY_HELD',pid,c,s,'REST_CONSUMPTION_UNCONFIRMED')end
  end
  if recover and s and s.phase=='REALLOCATING' then
   local u=unit(pid,s.team.id);local b=binding(u)
   assert(M.Same(s.team,teamRef(b)),'REST_BOUND_TEAM_CHANGED')
   if not b.target then
    local n=cp(b);n.target={token=f.token,reference=ref(c),x=c:GetX(),y=c:GetY()};writeUnit(u,b,n)
   else assert(target(pid,b):GetID()==c:GetID(),'REST_TARGET_CHANGED')end
   log('REST_RESTORED',pid,c,s)
  end
  if request then requireCurrent(c,a,f.token,stamp)end
  return true
 end
 local function flush(cause,request)
  -- Keep dirty work and event pairs intact while authoritative dependencies wait.
  if not initialize(cause)then return false,'REST_SYNC_NOT_READY'end
  local todo=dirty;dirty={}
  for pid,ids in pairs(todo)do
   local function visit(id,c)
    local k=key(pid,id);local selected=request and request.owner==pid and request.city==id
    local ok,result=pcall(function()
     c=c or city(pid,id)
     if not c or c:GetOwner()~=pid or not store.Owns(c)then recovery[k]=nil;return 'IRRELEVANT'end
     local saved=recovery[k]
     if saved and not M.Same(saved,ref(c))then recovery[k]=nil;saved=nil end
     local synced=sync(pid,c,saved~=nil,selected and request)
     if synced==true then recovery[k]=nil end
     return synced
    end)
    local reason=not ok and code(result,'Restructuring.Sync.'..k) or nil
    if selected then request.result=ok and result or false;request.reason=reason end
    if not ok then log('REST_SYNC_HELD',pid,c,nil,reason)end
   end
   if ids.all then for _,c in Players[pid]:GetCities():Members()do visit(c:GetID(),c)end
   else for id in pairs(ids)do visit(id)end end
  end
  if request then
   if request.result==nil then return false,'REST_SYNC_CITY_UNAVAILABLE'end
   return request.result,request.reason
  end
 end
 function d.Flush(cause,request)
  if busy then return false,'REST_SYNC_BUSY'end
  busy=true
  local ok,result,reason=pcall(flush,cause,request)
  busy=false
  if not ok then
   if not request then error(result,0)end
   if request.result~=nil then return request.result,request.reason end
   return false,code(result)
  end
  return result,reason
 end
 -- Investment completion already proves the changed city. Reuse the normal
 -- derived-marker writer; no player scan, retained fact packet or timer.
 function d.Refresh(pid,id,reference)
  if not P.IsTestPlayer(pid) or type(id)~='number' then return 'IRRELEVANT'end
  mark(pid,id)
  return d.Flush('CITY_REFRESH',{owner=pid,city=id,reference=reference})
 end
 function d.Request(pid,p)
  if not P.IsTestPlayer(pid) or type(p)~='table' or type(p.Token)~='string' or #p.Token>100 then return end
  if p.Action=='REST_READ' then return d.Read(pid,p.UnitID)end
  if busy then return end
  local k=key(pid,p.UnitID);local irreversible=false
  local ok,err=pcall(function()
   local v=d.Read(pid,p.UnitID);assert(v.legal,v.reason or 'REST_INELIGIBLE')
   if p.Action=='REST_PREPARE' then
    v.prepared=nil;plans[k]={token=p.Token,view=cp(v)};d.Read(pid,p.UnitID);return
   end
   assert(p.Action=='REST_CONFIRM','REST_ACTION_UNKNOWN')
   local plan=assert(plans[k],'REST_PREPARE_FIRST');assert(p.PlanToken==plan.token,'REST_PREVIEW_STALE')
   v.prepared=nil;assert(M.Same(v,plan.view),'REST_PREVIEW_STALE');plans[k]=nil;busy=true
   local u=unit(pid,p.UnitID);local b=binding(u);local psite=place(pid,u);local c=psite.city
   if v.action=='LIQUIDATE' then
    irreversible=true
    local n=cp(b);n.target={token=store.HistoricalReference(c).token,reference=ref(c),x=c:GetX(),y=c:GetY()}
    writeUnit(u,b,n) -- exact target reservation before any Potential debit
    local s=store.BeginRestructuring(pid,c,teamRef(b),p.Token)
    marker(c,S.DISRUPTION,true);mark(pid,c:GetID());log('REST_LIQUIDATED',pid,c,s)
   else
    assert(target(pid,b):GetID()==c:GetID(),'REST_TARGET_CHANGED');irreversible=true
    local s=store.ConfigureRestructuring(pid,c,teamRef(b),psite.kind,psite.first)
    assert(M.Same(store.RestructuringState(pid,c),s),'REST_CONFIGURATION_READBACK')
    -- Single native call; persisted intent blocks repeats if any result is unknown.
    Players[pid]:GetUnits():Destroy(u)
    assert(not Players[pid]:GetUnits():FindID(p.UnitID),'REST_CONSUMPTION_UNCONFIRMED')
    store.ConfirmRestructuringConsumption(pid,c,teamRef(b))
    store.FinishRestructuring(pid,c,teamRef(b));finishDisruption(c,b.target.reference,b.target.token);mark(pid,c:GetID())
    log('REST_CONFIGURED',pid,c,s,nil,true)
   end
  end)
  busy=false
  local reason=not ok and code(err) or nil
  if not ok then
   d.errors[k]=reason;log('REST_REQUEST_HELD',pid,nil,nil,reason)
   if irreversible then plans[k]=nil end
  end
  d.Flush();d.Read(pid,p.UnitID)
  d.lastRequest={owner=pid,unit=p.UnitID,token=p.Token,ok=ok,reason=reason}
  ExposedMembers.SPC_RestructuringReply=d.lastRequest
 end
 local function admit(pid)
  local list=births[pid];local queue=completed[pid]
  if not list or not queue then return end
  -- Match by native city tile first. A displaced birth is accepted only when
  -- one completion and one birth remain in this publish batch, never by nearest city.
  local remaining={};for id in pairs(list)do local u=teamUnit(pid,id);if u and u:GetProperty(M.UNIT_KEY)==nil then remaining[#remaining+1]=u end end
  local orders={};for cid,count in pairs(queue)do for i=1,count do orders[#orders+1]=cid end end
  if #orders~=#remaining then return end
  while #remaining>0 do
   local index,order
   for i,u in ipairs(remaining)do for j,cid in ipairs(orders)do local c=city(pid,cid);if c and u:GetX()==c:GetX() and u:GetY()==c:GetY()then index=i;order=j;break end end;if index then break end end
   if not index and #remaining==1 then index=1;order=1 end
   if not index then log('REST_TRAINING_HELD',pid,nil,nil,'REST_BIRTH_AMBIGUOUS');return end
   local u=remaining[index];local c=assert(city(pid,orders[order]),'REST_SOURCE_UNAVAILABLE');local a=store.HistoricalReference(c)
   local b={version=1,owner=pid,id=u:GetID(),uid=a.token..':REST:'..u:GetID()..':'..Game.GetCurrentGameTurn(),source=a}
   writeUnit(u,nil,b);list[u:GetID()]=nil;queue[c:GetID()]=queue[c:GetID()]-1
   table.remove(remaining,index);table.remove(orders,order);log('REST_TRAINED',pid,c,{team=b,phase='AVAILABLE'})
   d.Read(pid,u:GetID())
  end
  births[pid]=nil;completed[pid]=nil
 end
 local function hook(name,fn)local e=P.Field(Events,name);if e and e.Add then e.Add(fn)end end
 hook('UnitAddedToMap',function(pid,id)
  if not P.IsTestPlayer(pid)then return end
  local u=teamUnit(pid,id);if not u or u:GetProperty(M.UNIT_KEY)~=nil then return end
  births[pid]=births[pid] or {};births[pid][id]=true
 end)
 hook('CityProductionCompleted',function(pid,cid,kind,index,cancelled)
  if not P.IsTestPlayer(pid) or cancelled or kind~=0 then return end
  local row=P.Info('Units',index);if not row or row.UnitType~=M.UNIT then return end
  completed[pid]=completed[pid] or {};completed[pid][cid]=(completed[pid][cid] or 0)+1
 end)
 hook('GameCoreEventPublishComplete',function()
  if busy then return end
  if not d.ready then d.Flush('EVENT_PUBLISH');if not d.ready then return end end
  for pid in pairs(births)do
   local ok,err=pcall(admit,pid)
   if not ok then
    log('REST_TRAINING_HELD',pid,nil,nil,code(err,'Restructuring.Admit.'..pid))
   end
  end
  d.Flush()
 end)
 hook('UnitRemovedFromMap',function(pid,id)plans[key(pid,id)]=nil;d.views[key(pid,id)]=nil;d.errors[key(pid,id)]=nil;if births[pid]then births[pid][id]=nil end end)
 hook('PlayerTurnDeactivated',function(pid)
  if births[pid] or completed[pid]then log('REST_TRAINING_HELD',pid,nil,nil,'REST_TRAINING_EVENT_PAIR_INCOMPLETE')end
  births[pid]=nil;completed[pid]=nil -- unmatched event pairs never survive a turn boundary
 end)
 for _,event in ipairs({'UnitMoveComplete','UnitMovementPointsChanged'})do hook(event,function(pid,id)if P.IsTestPlayer(pid)and teamUnit(pid,id)then d.Read(pid,id)end end)end
 local function playerChanged(pid)
  if not P.IsTestPlayer(pid)then return end;mark(pid);d.Flush('PLAYER_EVENT')
  if not d.ready then return end
  for _,u in Players[pid]:GetUnits():Members()do local row=P.Info('Units',u:GetType());if row and row.UnitType==M.UNIT then d.Read(pid,u:GetID())end end
 end
 hook('PlayerTurnActivated',playerChanged)
 -- Each committed ACTIVE transition immediately updates the training marker.
 -- Team eligibility uses Potential, not the arrived capacity.
 shared.NativeFacts.OnCapacity(function(pid,cities)
  for _,id in ipairs(cities)do mark(pid,id)end
  d.Flush('CAPACITY_CHANGED')
 end)
 hook('LoadScreenClose',function()
  -- An optional refresh signal, not the sole startup gate or a new context.
  -- Session tables belong to Start; duplicate delivery must not erase live work.
  log('REST_LOAD_BEGIN')
  for pid in pairs(Players)do if P.IsTestPlayer(pid)then mark(pid)end end;d.Flush('LOAD_EVENT')
  log('REST_LOAD_RETURNED')
 end)
 function d.FactChanged(e)
  local result,reason=d.Refresh(e.player,e.city,e.reference)
  if result~='IRRELEVANT' and e.causes.RESTRUCTURING_COMMITTED then d.Publish(e.player)end
  return result,reason
 end
 local function dissolveTeam(team)
  local units=Players[team.owner]:GetUnits()
  local u=units:FindID(team.id)
  if not u then return end
  assert(M.Same(teamRef(binding(u)),team),'REST_EXIT_TEAM_CHANGED')
  units:Destroy(u)
  assert(not Players[team.owner]:GetUnits():FindID(team.id),'REST_EXIT_TEAM_UNCONFIRMED')
 end
 store.RegisterExit('Restructuring',function(c,loss)
  for k,r in pairs(recovery)do if r.x==c:GetX() and r.y==c:GetY()then recovery[k]=nil end end
  local k=key(loss.target.x,loss.target.y);local prior=cleanupErrors[k]
  store.RemoveOwned(c,loss,{S.ACCESS,S.DISRUPTION})
  if cleanupErrors[k]==prior then cleanupErrors[k]=nil end
  local s=store.RestructuringExit(c)
  if s and s.phase=='DISCARDED' then
   dissolveTeam(s.team)
   log('REST_TARGET_LOST',loss.origin.owner,c,s)
  end
 end)
 store.RegisterDestruction('Restructuring',function(_,_,token)
  local team=store.DestroyedRestructuringTeam(token)
  if team then dissolveTeam(team)end
 end)
 store.RegisterReturn('Restructuring',function(pid,c)mark(pid,c:GetID())end)
 -- Handles an already-readable loaded Store even if its load signal preceded us.
 d.Flush('START')
end
