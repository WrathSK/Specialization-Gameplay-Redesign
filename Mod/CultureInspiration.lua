include('RuntimeWork')
include('CultureInspirationModel')
include('CurrentSpecializationFacts')
include('SafeCallbacks')
include('NetworkInput')
-- Current derived city effect. No Property, investment or historical GPP ledger.
SPCCultureInspiration={}
function SPCCultureInspiration.Start(P,shared)
 local M=SPCCultureInspirationModel
 local d={ready=false,busy=false,records={},errors={},changes=0};shared.CultureInspiration=d
 local ownedIndex={}
 local health=SPCRuntimeWork.NativeHealth(P,shared,d,function(id)return ownedIndex[id]==true end,function(scope)d.MarkAudit(scope)end)
 local ids;local pendingCleanup={};local owned={}
 for _,name in ipairs(M.Owned)do owned[name]=true end
 function d.IsOwnedCarrier(name)return owned[name]==true end
 local function key(pid,cid)return tostring(pid)..':'..tostring(cid)end
 local function validate()
  if ids then return end
  local nextIDs,nextOwned={},{};local args,attachments={},{}
  for _,a in ipairs(assert(P.Rows('ModifierArguments'),'INSP_DB_UNKNOWN'))do
   if a.ModifierId:find('^SPC_INSPIRATION_ERA_')then args[a.ModifierId]=args[a.ModifierId] or {};args[a.ModifierId][a.Name]=a.Value end
  end
  for _,a in ipairs(assert(P.Rows('BuildingModifiers'),'INSP_DB_UNKNOWN'))do
   if owned[a.BuildingType]then attachments[a.BuildingType]=attachments[a.BuildingType] or {};table.insert(attachments[a.BuildingType],a.ModifierId)end
  end
  local dm=assert(P.Info('DynamicModifiers','MODIFIER_CITY_INCREASE_GREAT_PERSON_POINT_BONUS'),'INSP_EFFECT_MISSING')
  assert(dm.CollectionType=='COLLECTION_OWNER' and dm.EffectType=='EFFECT_ADJUST_CITY_GREAT_PERSON_POINTS_MODIFIER','INSP_EFFECT_SCOPE_INVALID')
  for e,name in ipairs(M.Owned)do
   local b=assert(P.Info('Buildings',name),'INSP_DEFINITION_MISSING');local mid='SPC_INSPIRATION_ERA_'..e
   local m=assert(P.Info('Modifiers',mid),'INSP_MODIFIER_MISSING');local a=args[mid];local links=attachments[name]
   assert((b.InternalOnly==1 or b.InternalOnly==true) and b.PrereqDistrict=='DISTRICT_CITY_CENTER' and b.CitizenSlots==0 and b.Housing==0,'INSP_CARRIER_INVALID')
   assert(m.ModifierType=='MODIFIER_CITY_INCREASE_GREAT_PERSON_POINT_BONUS' and not m.OwnerRequirementSetId and not m.SubjectRequirementSetId,'INSP_MODIFIER_INVALID')
   assert(a and tonumber(a.Amount)==e*M.PercentPerEra and a.GreatPersonClassType==nil,'INSP_AMOUNT_INVALID')
   assert(links and #links==1 and links[1]==mid,'INSP_ATTACHMENT_INVALID');nextIDs[name]=b.Index;nextOwned[b.Index]=true
  end
  ids=nextIDs;ownedIndex=nextOwned
 end
 local function present(c,name)
  local v=P.HasBuilding(c:GetBuildings(),ids[name]);assert(type(v)=='boolean','INSP_PRESENCE_UNKNOWN');return v
 end
 local legacySuffixes={1,3,6,10}
 local legacyIDs
 local function validateLegacy()
  if legacyIDs then return end
  local found={}
  for _,suffix in ipairs(legacySuffixes)do
   local name='BUILDING_SPC_INSPIRE_PROBE_'..suffix
   local b=assert(P.Info('Buildings',name),'INSPIRE_DEFINITION_MISSING')
   assert((b.InternalOnly==1 or b.InternalOnly==true) and b.PrereqDistrict=='DISTRICT_CITY_CENTER' and b.CitizenSlots==0 and b.Housing==0,'INSPIRE_CARRIER_INVALID')
   local mid='SPC_INSPIRE_PROBE_'..suffix
   local m=P.Info('Modifiers',mid)
   assert(m and m.ModifierType=='MODIFIER_SINGLE_CITY_ADJUST_GREAT_PERSON_POINT','INSPIRE_MODIFIER_INVALID')
   local a={}
   for _,row in ipairs(assert(P.Rows('ModifierArguments'),'INSPIRE_DB_UNKNOWN'))do if row.ModifierId==mid then a[row.Name]=row.Value end end
   assert(tonumber(a.Amount)==suffix/10 and a.GreatPersonClassType=='GREAT_PERSON_CLASS_SCIENTIST','INSPIRE_AMOUNT_INVALID')
   local n=0
   for _,row in ipairs(assert(P.Rows('BuildingModifiers'),'INSPIRE_DB_UNKNOWN'))do
    if row.BuildingType==name then assert(row.ModifierId==mid,'INSPIRE_ATTACHMENT_INVALID');n=n+1 end
   end
   assert(n==1,'INSPIRE_ATTACHMENT_MISSING')
   found[suffix]=b.Index
  end
  legacyIDs=found
 end
 local function legacyPresent(c,id)
  local has=P.HasBuilding(c:GetBuildings(),id)
  assert(type(has)=='boolean','INSPIRE_PRESENCE_UNKNOWN')
  return has
 end
 local function withdrawLegacy(c)
  validateLegacy()
  local failure,conflict
  for _,suffix in ipairs(legacySuffixes)do
   local id=legacyIDs[suffix]
   local removing=false
   local ok,why=pcall(function()
    if legacyPresent(c,id)then
     removing=true
     P.RemoveBuilding(c:GetBuildings(),id)
     assert(not legacyPresent(c,id),'INSPIRE_REMOVE_UNCONFIRMED')
    end
   end)
   if not ok then
    failure=failure or why
    if removing then conflict=why end
   end
  end
  if conflict then error('INSPIRE_REMOVE_UNCONFIRMED: '..tostring(conflict))end
  assert(not failure,failure)
 end
 local function project(c,want,expected)
  validate();d.writing=key(c:GetOwner(),c:GetID())
  local function current()
   if expected then assert(c:GetOwner()==expected.owner and P.IsTestPlayer(expected.owner)
    and SPCNetworkInput.Reference(c)==expected.reference,'INSP_REFERENCE_CHANGED')end
  end
  local ok,why=pcall(function()
   local failure
   for _,name in ipairs(M.Owned)do
    local good,err=pcall(function()
     local has=present(c,name);local damaged=false
     if has and name==want then damaged=c:GetBuildings():IsPillaged(ids[name]);assert(type(damaged)=='boolean','INSP_HEALTH_UNKNOWN')end
     if has and (name~=want or damaged)then
      health.Remove(c,ids[name]);assert(not present(c,name),'INSP_REMOVE_UNCONFIRMED');d.changes=d.changes+1
     end
    end)
    if not good then failure=failure or err end
   end
   assert(not failure,failure);current()
   if want and not present(c,want)then
    health.Create(c,ids[want]);current()
    assert(present(c,want),'INSP_CREATE_UNCONFIRMED');d.changes=d.changes+1
   end
   current()
  end)
  d.writing=nil;assert(ok,why)
 end
 local function prepare(c)
  local ok,why=pcall(withdrawLegacy,c)
  local _,_,eligibility=P.IsTestPlayer(c:GetOwner())
  if eligibility=='INELIGIBLE' or (not ok and tostring(why):find('INSPIRE_REMOVE_UNCONFIRMED',1,true))then project(c,nil)end
  assert(ok,why)
 end
 local function ready()
  if d.ready then return true end
  if d.initializing or d.startupFailed then return false end
  d.initializing=true
  local ok,result=pcall(function()
   validate();local all={};local supported=false
   for _,player in pairs(Players)do local cities=player:GetCities();if cities then for _,c in cities:Members()do
    all[#all+1]=c;assert(#all<=2048,'INSP_CLEANUP_SCOPE_LIMIT');if P.IsTestPlayer(c:GetOwner())then supported=true end
   end end end
   if not supported then return false end
   -- One startup pass replaces the retired probe's pass, including foreign saved carriers.
   for _,c in ipairs(all)do
    local good,err=pcall(prepare,c)
    if not good then local k=key(c:GetOwner(),c:GetID());pendingCleanup[k]=true;d.errors[k]=tostring(err):sub(1,180)end
   end
   d.ready=true;return true
  end)
  d.initializing=false
  if not ok then d.startupFailed=true;d.startupError=tostring(result):sub(1,180)end
  if ok and result then SPCRuntimeWork.WakeFactOwner(shared,'CultureInspiration')end
  return ok and result
 end
 local function reconcile(pid,c)
  assert(P.IsTestPlayer(pid) and c:GetOwner()==pid,'INSP_OWNER_UNKNOWN')
  local k=key(pid,c:GetID());local reference=SPCNetworkInput.Reference(c);local old=d.records[k]
  if pendingCleanup[k]then prepare(c);pendingCleanup[k]=nil end
  local ok,p=pcall(function()
   local f=SPCCurrentSpecializationFacts.Read(P,shared,pid,c)
   SPCCurrentSpecializationFacts.Require(shared,f,'INSP_FACT_UNKNOWN',k)
   -- No Shared D, buildings, workers, full work list or diagnostic construction.
   local w
   if f.validity=='VERIFIED' and f.identity=='CULTURE' and type(f.potential)=='number' and f.potential>=4
    and f.activeStatus=='KNOWN' and type(f.active)=='number' and f.active>=4 then
    w=shared.GreatWorkFacts.Summary(pid,c:GetID())
    if w then assert(w.reference==reference,'INSP_REFERENCE_CHANGED')end
   end
   return M.Plan(f,w)
  end)
  if not ok then
   if old and old.reference~=reference then project(c,nil);d.records[k]=nil
   elseif not old then d.records[k]={owner=pid,reference=reference,x=c:GetX(),y=c:GetY()}end
   error(p)
  end
  assert(c:GetOwner()==pid and SPCNetworkInput.Reference(c)==reference,'INSP_REFERENCE_CHANGED')
  local written,why=pcall(project,c,p.carrier,{owner=pid,reference=reference})
  if not written then local cleared,err=pcall(project,c,nil);d.records[k]=nil;error(cleared and why or err)end
  p.owner=pid;p.cityID=c:GetID();p.reference=reference;p.x=c:GetX();p.y=c:GetY()
  d.records[k]=p;d.errors[k]=nil
 end
 local function audit(scope,taking)
  local complete=true
  local ok,why=pcall(function()
   return SPCRuntimeWork.AuditOwners(P,scope,function(pid,player)
    local cities=player:GetCities();local seen={}
    local function visit(c)
     local k=key(pid,c:GetID());seen[k]=true;P.Count('city_scan')
     local good,err=pcall(reconcile,pid,c);if not good then d.errors[k]=tostring(err):sub(1,180);complete=false end
    end
    if scope and scope.city~=nil then
     local c=cities:FindID(scope.city);if c and SPCRuntimeWork.AuditCityOwned(c,pid,taking)then visit(c)end
    else
     for _,c in cities:Members()do if SPCRuntimeWork.AuditCityOwned(c,pid,taking)then visit(c)end end
     for k,p in pairs(d.records)do if p.owner==pid and not seen[k]then d.records[k]=nil end end
     local prefix=pid..':'
     for k in pairs(d.errors)do if k:sub(1,#prefix)==prefix and not seen[k]then d.errors[k]=nil;pendingCleanup[k]=nil end end
    end
   end,taking)
  end)
  d.error=not ok and tostring(why):sub(1,180) or nil
  return ok and why and complete
 end
 local direct,mark,flush,accept=SPCRuntimeWork.NewAudit(P,shared,d,'CultureInspiration',audit,{receipts=true})
 d.MarkAudit=mark;d.FlushAudit=flush
 local function refresh(scope,taking)
  if d.initializing then if not taking then mark(scope)end;return false end
  if scope and scope.player~=nil then
   local eligible,_,status=P.IsTestPlayer(scope.player)
   if not eligible then return taking and status=='INELIGIBLE' or false end
  end
  if not d.ready then
   local ok,why=pcall(ready)
   if not ok or not why then d.error=not ok and tostring(why):sub(1,180) or d.startupError or 'INSP_NOT_READY';return false end
  end
  if taking then return accept(scope)end
  return direct(scope)
 end
 function d.Audit(scope)return refresh(scope,false)end
 function d.AcceptFact(scope)return refresh(scope,true)end
 function d.CollectionConfirmed(pid)
  if P.IsTestPlayer(pid) and not d.ready then return d.Audit({player=pid})end
 end
 function d.Describe(pid,c)
  local k=key(pid,c:GetID());local reference=SPCNetworkInput.Reference(c);local p=d.records[k]
  if p and p.reference~=reference then p=nil end
  local err=d.errors[k] or d.startupError or d.error;local lines={Locale.Lookup('LOC_SPC_INSPIRATION_AUTO')}
  if err or not p or not p.status then lines[#lines+1]=Locale.Lookup('LOC_SPC_INSPIRATION_PENDING')
  elseif p.status=='INACTIVE'then lines[#lines+1]=Locale.Lookup('LOC_SPC_INSPIRATION_INACTIVE')
  else lines[#lines+1]=Locale.Lookup('LOC_SPC_INSPIRATION_CURRENT',p.eras,p.percent)end
  local unresolved=0;for _ in pairs(pendingCleanup)do unresolved=unresolved+1 end
  if unresolved>0 then lines[#lines+1]=Locale.Lookup('LOC_SPC_INSPIRATION_CLEANUP_PENDING',unresolved)end
  lines[#lines+1]=Locale.Lookup('LOC_SPC_INSPIRATION_NOTE')
  return table.concat(lines,'\n'),{owner=pid,city=c:GetID(),reference=reference,eras=p and p.eras,percent=p and p.percent,
   status=err and 'UNKNOWN' or p and p.status or 'UNKNOWN',error=err}
 end
 local function bind(name,fn)local e=P.Field(Events,name);if e and e.Add then e.Add(fn)end end
 bind('LoadScreenClose',function()
  d.ready=false;d.startupFailed=nil;d.startupError=nil;d.records={};d.errors={};d.pending=nil;pendingCleanup={};ids=nil;d.Audit()
 end)
 -- NativeFacts owns governor qualification causes; declared ACTIVE delivery is deferred.
 SPCRuntimeWork.TargetHook(P,Events,'CityTransfered',d.MarkAudit)
 SPCRuntimeWork.TargetHook(P,Events,'CityRemovedFromMap',function(scope)d.MarkAudit({player=scope and scope.player})end)
 if not shared.DistrictCompleteness then
  for _,name in ipairs({'DistrictPillaged','DistrictRepaired','DistrictRemovedFromMap','DistrictBuildProgressChanged'})do SPCRuntimeWork.TargetHook(P,Events,name,d.Audit)end
 end
 local lastTurn
 bind('PlayerTurnActivated',function(pid)
  if P.IsTestPlayer(pid)then local turn=Game.GetCurrentGameTurn();if lastTurn~=turn then lastTurn=turn;d.Audit({player=pid})end end
 end)
 shared.GreatWorkFacts.RegisterConsumer('CultureInspiration',function(pid,changed)
  if not P.IsTestPlayer(pid)then return end
  local failure
  if not d.ready then
   if not d.Audit({player=pid})then failure=true end
  else for _,cid in ipairs(changed)do if not d.Audit({player=pid,city=cid})then failure=true end end end
  for _,cid in ipairs(changed)do if d.errors[key(pid,cid)]then failure=true end end
  assert(not failure and d.ready and not d.error and not d.auditError,'INSP_COLLECTION_DELIVERY_PENDING')
 end)
 local store=shared.CityProgressionStore
 store.RegisterExit('CultureInspiration',function(c,loss)
  assert(store.IsExitTarget(c,loss),'INSP_EXIT_UNCONFIRMED');store.RemoveOwned(c,loss,M.Owned)
  withdrawLegacy(c)
  for k,p in pairs(d.records)do if p.owner==loss.origin.owner and p.x==c:GetX() and p.y==c:GetY()then d.records[k]=nil;d.errors[k]=nil;pendingCleanup[k]=nil end end
 end)
 store.RegisterReturn('CultureInspiration',function(pid,c)d.MarkAudit({player=pid,city=c:GetID()})end)
 return d
end
