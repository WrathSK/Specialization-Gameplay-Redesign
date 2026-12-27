include('RuntimeWork')
include('CurrentSpecializationFacts')
include('SafeCallbacks')
include('NetworkInput')
-- City history is owned by CityProgressionStore; this module owns only derived carriers.
SPCCultureInsightsTourism={Max=192,Owned={}}
local M=SPCCultureInsightsTourism
for n=1,M.Max do M.Owned[n]='BUILDING_SPC_INSIGHT_TOURISM_'..n end
function M.Plan(f,records,ownCiv)
 assert(f and f.validity=='VERIFIED','INSIGHT_FACT_UNKNOWN')
 if f.identity~='CULTURE' then return 0 end
 assert(type(f.potential)=='number','INSIGHT_POTENTIAL_UNKNOWN')
 if f.potential<4 then return 0 end
 assert(f.activeStatus=='KNOWN' and type(f.active)=='number','INSIGHT_ACTIVE_UNKNOWN')
 if f.active<4 then return 0 end
 assert(type(records)=='table' and type(ownCiv)=='string','INSIGHT_HISTORY_UNKNOWN')
 local n,total=0,0
 for _,r in pairs(records)do
  assert(type(r)=='table' and type(r.civ)=='string' and (r.category=='PEOPLE' or r.category=='WORKS' or r.category=='PLACES'),'INSIGHT_RECORD_UNKNOWN')
  total=total+1;if r.civ~=ownCiv then n=n+1 end
 end
 assert(total<=M.Max,'INSIGHT_RANGE_UNKNOWN');return n
end
function M.Start(P,shared,onTourism)
 local store=assert(shared.CityProgressionStore,'INSIGHT_STORE_REQUIRED')
 local d={records={},errors={},ready=false,busy=false};shared.CultureInsightsTourism=d
 local ownedIndex={}
 local health=SPCRuntimeWork.NativeHealth(P,shared,d,function(id)return ownedIndex[id]==true end,function(scope)d.MarkAudit(scope)end)
 local ids,owned={},{};for _,name in ipairs(M.Owned)do owned[name]=true end
 local function key(c)return tostring(c:GetOwner())..':'..tostring(c:GetID())end
 local function ref(c)return SPCNetworkInput.Reference(c)end
 local function validate()
  if ids[1]then return end
  local dm=assert(P.Info('DynamicModifiers','MODIFIER_SINGLE_CITY_ADJUST_TOURISM_LATE_ERAS'),'INSIGHT_EFFECT_MISSING')
  assert(dm.CollectionType=='COLLECTION_OWNER' and dm.EffectType=='EFFECT_ADJUST_CITY_TOURISM_LATE_ERAS','INSIGHT_EFFECT_INVALID')
  local args,links={},{}
  for _,a in ipairs(P.Rows('ModifierArguments'))do if a.ModifierId:match('^SPC_INSIGHT_TOURISM_')then
   args[a.ModifierId]=args[a.ModifierId] or {};args[a.ModifierId][a.Name]=a.Value
  end end
  for _,a in ipairs(P.Rows('BuildingModifiers'))do if owned[a.BuildingType]then
   links[a.BuildingType]=links[a.BuildingType] or {};table.insert(links[a.BuildingType],a.ModifierId)
  end end
  local nextIDs,nextOwned={},{}
  for n,name in ipairs(M.Owned)do
   local b=assert(P.Info('Buildings',name),'INSIGHT_CARRIER_MISSING');local mid='SPC_INSIGHT_TOURISM_'..n
   local m=assert(P.Info('Modifiers',mid),'INSIGHT_MODIFIER_MISSING');local a=args[mid];local l=links[name]
   assert((b.InternalOnly==true or b.InternalOnly==1) and b.PrereqDistrict=='DISTRICT_CITY_CENTER' and b.CitizenSlots==0 and b.Housing==0,'INSIGHT_CARRIER_INVALID')
   assert(m.ModifierType=='MODIFIER_SINGLE_CITY_ADJUST_TOURISM_LATE_ERAS' and not m.OwnerRequirementSetId and not m.SubjectRequirementSetId,'INSIGHT_MODIFIER_INVALID')
   assert(a and tonumber(a.Modifier)==2*n and a.MinimumEra=='ERA_ANCIENT' and not a.GreatWorkObjectType,'INSIGHT_ARGUMENT_INVALID')
   assert(l and #l==1 and l[1]==mid,'INSIGHT_ATTACHMENT_INVALID');nextIDs[n]=b.Index;nextOwned[b.Index]=true
  end
  ids=nextIDs;ownedIndex=nextOwned
 end
 local function has(c,n)
  local yes=P.HasBuilding(c:GetBuildings(),ids[n]);assert(type(yes)=='boolean','INSIGHT_PRESENCE_UNKNOWN');return yes
 end
 local function remove(c,n)
  if n and n>0 and has(c,n)then health.Remove(c,ids[n]);assert(not has(c,n),'INSIGHT_REMOVE_UNCONFIRMED')end
 end
 local function clear(c)
  -- Full withdrawal is reserved for known exits and failed projection writes.
  d.writing=key(c);local ok,err=pcall(function()for n=1,M.Max do remove(c,n)end end);d.writing=nil
  assert(ok,err)
 end
 local function reconcile(pid,c)
  validate();local k=key(c);local reference=ref(c);local old=d.records[k]
  if old and old.reference~=reference then clear(c);old=nil end
  if not old then
   old={reference=reference,x=c:GetX(),y=c:GetY(),owner=pid};d.records[k]=old
  end
  local f=SPCCurrentSpecializationFacts.Read(P,shared,pid,c)
  SPCCurrentSpecializationFacts.Require(shared,f,'INSIGHT_FACT_UNKNOWN',k)
  local records,civ
  if f.validity=='VERIFIED' and f.identity=='CULTURE' and f.potential and f.potential>=4 and f.activeStatus=='KNOWN' and f.active and f.active>=4 then
   records=store.ExpeditionInsights(pid,c)
   local config=PlayerConfigurations and PlayerConfigurations[pid]
   civ=config and config:GetCivilizationTypeName()
  end
  local n=M.Plan(f,records,civ)
  assert(c:GetOwner()==pid and ref(c)==reference,'INSIGHT_REFERENCE_CHANGED')
  d.writing=k
  local ok,err=pcall(function()
   if old.n==nil then
    for i=1,M.Max do if i~=n then remove(c,i)end end
   elseif old.n~=n then remove(c,old.n)end
   if n>0 then
    local present=has(c,n)
    if present then
     local damaged=c:GetBuildings():IsPillaged(ids[n]);assert(type(damaged)=='boolean','INSIGHT_HEALTH_UNKNOWN')
     if damaged then remove(c,n);present=false end
    end
    if not present then health.Create(c,ids[n]);assert(has(c,n),'INSIGHT_CREATE_UNCONFIRMED')end
   end
   assert(c:GetOwner()==pid and ref(c)==reference,'INSIGHT_REFERENCE_CHANGED')
  end)
  d.writing=nil
  if not ok then d.records[k]=nil;local cleared,why=pcall(clear,c);error(cleared and err or why)end
  old.n=n;d.errors[k]=nil
 end
 local function ready()
  if d.ready then return true end
  if d.initializing then return false end
  d.initializing=true
  local ok,why=pcall(function()
   validate()
    -- Only a confirmed unsupported owner authorizes an unconditional withdrawal.
    d.records={};d.errors={}
    for _,p in pairs(Players)do local cities=p:GetCities();if cities then for _,c in cities:Members()do
     local _,_,eligibility=P.IsTestPlayer(c:GetOwner())
     if eligibility=='INELIGIBLE' then clear(c)end
    end end end
   d.ready=true
  end)
  d.initializing=false;d.error=not ok and tostring(why):sub(1,180) or nil
  if ok then SPCRuntimeWork.WakeFactOwner(shared,'CultureInsightsTourism')end
  return ok
 end
 local function audit(scope,taking)
  local complete=true
  local ok,err=pcall(function()
   local seen={}
   local covered=SPCRuntimeWork.AuditOwners(P,scope,function(pid,p)
    local function visit(c)
     local k=key(c);seen[k]=true
     local good,why=pcall(reconcile,pid,c);if not good then d.errors[k]=tostring(why):sub(1,180);complete=false end
    end
    if scope and scope.city~=nil then
     local c=p:GetCities():FindID(scope.city)
     if c and SPCRuntimeWork.AuditCityOwned(c,pid,taking)then visit(c)end
    else for _,c in p:GetCities():Members()do if store.Owns(c)then visit(c)end end end
   end,taking)
   if (not taking or covered) and (not scope or scope.city==nil)then
    for k,p in pairs(d.records)do if (not scope or scope.player==nil or p.owner==scope.player) and not seen[k]then d.records[k]=nil;d.errors[k]=nil end end
    for k in pairs(d.errors)do
     local pid=tonumber(k:match('^(%d+):'))
     if (not scope or scope.player==nil or pid==scope.player) and not seen[k]then d.errors[k]=nil end
    end
   end
   return covered and complete
  end)
  d.error=not ok and tostring(err):sub(1,180) or nil
  return ok and err
 end
 local direct,mark,flush,accept=SPCRuntimeWork.NewAudit(P,shared,d,'CultureInsightsTourism',audit,{receipts=true})
 d.MarkAudit=mark;d.FlushAudit=flush
 local function refresh(scope,taking)
  if d.initializing then if not taking then mark(scope)end;return false end
  if scope and scope.player~=nil then
   local eligible,_,status=P.IsTestPlayer(scope.player)
   if not eligible then return taking and status=='INELIGIBLE' or false end
  end
  if not d.ready and not ready()then return false end
  if taking then return accept(scope)end
  return direct(scope)
 end
 function d.Audit(scope)return refresh(scope,false)end
 function d.AcceptFact(scope)return refresh(scope,true)end
 function d.Describe(pid,c)
  local k=key(c);local p=d.records[k];local err=d.errors[k] or d.error
  local known=p and p.n~=nil and p.reference==ref(c) and not err
  local percent=known and 2*p.n or nil
  if onTourism then pcall(function()onTourism(pid,c:GetID(),percent)end)end
  return known and Locale.Lookup('LOC_SPC_INSIGHT_TOURISM_CURRENT',percent) or Locale.Lookup('LOC_SPC_INSIGHT_TOURISM_UNKNOWN')
 end
 local function bind(name,fn)local e=P.Field(Events,name);if e and e.Add then e.Add(fn)end end
 bind('LoadScreenClose',function()d.ready=false;d.records={};d.errors={};ids={};d.Audit()end)
 -- NativeFacts owns governor qualification causes; declared ACTIVE delivery is deferred.
 bind('PlayerTurnActivated',function(pid)if P.IsTestPlayer(pid)then d.Audit({player=pid})end end)
 -- Exact live carrier health is owned above; no dead city-buildings signal.
 store.RegisterExit('CultureInsightsTourism',function(c,loss)
  assert(store.IsExitTarget(c,loss),'INSIGHT_EXIT_UNCONFIRMED');store.RemoveOwned(c,loss,M.Owned)
  for k,p in pairs(d.records)do if p.owner==loss.origin.owner and p.x==c:GetX() and p.y==c:GetY()then d.records[k]=nil;d.errors[k]=nil end end
 end)
 store.RegisterReturn('CultureInsightsTourism',function(pid,c)d.MarkAudit({player=pid,city=c:GetID()})end)
 return d
end
