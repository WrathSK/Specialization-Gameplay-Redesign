-- AV2-A: accepted logical inputs, not a shared derived-result cache or save ledger.
SPCNetworkInput={}
local N=SPCNetworkInput
local function atom(v)
 local s=type(v)..':'..(type(v)=='number' and string.format('%.17g',v) or tostring(v));return #s..':'..s
end
function N.ReferenceParts(owner,id,x,y,token)
 for _,v in ipairs({owner,id,x,y})do assert(type(v)=='number' and v>=0 and v%1==0,'NETWORK_REFERENCE_UNAVAILABLE')end
 assert(type(owner)=='number' and type(id)=='number' and type(x)=='number' and type(y)=='number','NETWORK_REFERENCE_UNAVAILABLE')
 return table.concat({atom(owner),atom(id),atom(x),atom(y),atom(token)})
end
function N.Reference(c)
 return N.ReferenceParts(c:GetOwner(),c:GetID(),c:GetX(),c:GetY(),c:GetProperty('SPC_DEV_BINDING_B013_TOKEN'))
end
function N.Signature(input)
 local parts={atom(input.validity),atom(input.routeSignature),atom(input.capital),atom(input.kResearch),atom(input.kCulture),atom(input.contentRevision)}
 local ids={};for id in pairs(input.cities) do ids[#ids+1]=id end;table.sort(ids)
 for _,id in ipairs(ids) do local f=input.cities[id]
  parts[#parts+1]=table.concat({atom(id),atom(f.reference),atom(f.token),atom(f.specialization),atom(f.potential),
   atom(f.active),atom(f.firstID),atom(f.firstType),atom(f.reception),atom(f.provenance)})
  local role=input.unconfirmedRoles and input.unconfirmedRoles[id]
  if role then parts[#parts+1]=atom(role)end
 end
 return table.concat(parts)
end
function N.Capture(P,shared,pid,rows,routeSignature,previous,sampling)
 local player=assert(Players[pid],'NETWORK_PLAYER_UNAVAILABLE')
 local cities=player:GetCities();local capital=cities:GetCapitalCity()
 local out={validity='VERIFIED',routeSignature=routeSignature,cities={},capital=capital and capital:GetID() or nil,
  contentRevision=previous and previous.contentRevision,
  kResearch=SPCBoostConfig.k.RESEARCH,kCulture=SPCBoostConfig.k.CULTURE} -- NetworkBridge, the only builder, includes BoostConfig
 out.factAvailability='CONFIRMED';out.provenance={};out.factStamps={};out.factAuthority={}
 local function level(n)return type(n)=='number' and n>=0 and n<=4 and n%1==0 end
 local kinds={NONE=true,RESEARCH=true,CULTURE=true,INDUSTRY=true,COMMERCE=true}
 local count=0;local unresolved;local pendingCity
 for _,c in cities:Members() do
  P.Count('city_scan');count=count+1;assert(count<=512,'NETWORK_CITY_LIMIT')
  local id=c:GetID();assert(c:GetOwner()==pid and not out.cities[id],'NETWORK_CITY_REFERENCE_INVALID')
  local reference=N.Reference(c);local old=previous and previous.cities[id]
  if old and old.reference~=reference then old=nil end
  -- Scope versions come from synchronous invalidation, not the first delivered row.
  -- A missing/failed notification therefore cannot certify a stale sibling city.
  local stamp=sampling and sampling.provider.NetworkCityGeneration(pid,id)
  out.factStamps[id]=stamp
  -- Preserve the Store's existing commit/fault guard even before a post-commit
  -- role notification exists. Legacy/failed authority witnesses never authorize reuse.
  local authority
  if sampling and shared.CityProgressionStore and shared.CityProgressionStore.FactStamp then
   local known,value=pcall(shared.CityProgressionStore.FactStamp,pid,c)
   if known and type(value)=='string'then authority=value end
  end
  out.factAuthority[id]=authority
  local reusable=sampling and sampling.reuse and old and old.provenance=='CONFIRMED' and stamp~=nil
   and previous.factStamps and previous.factStamps[id]==stamp and authority~=nil
   and previous.factAuthority and previous.factAuthority[id]==authority
  if reusable and old.specialization~='NONE' and old.potential>=1 then
   -- Arrived management capacity is not part of the Store stamp; re-witness it
   -- so a capacity change never reuses an old ACTIVE.
   local known,current=pcall(function()
    return math.min(old.potential,shared.ManagementCapacity.Effective(pid,c))==old.active
   end)
   reusable=known and current
  end
  if reusable then
   local known,value=pcall(shared.CityProgressionStore.FactStamp,pid,c)
   reusable=known and value==authority
  end
  local ok,f
  if reusable then
   ok=true;f={specialization=old.specialization,potential=old.potential,active=old.active,token=old.token,
    firstID=old.firstID,firstType=old.firstType}
  else ok,f=pcall(function()return shared.EffectiveFacts.Read(pid,c)end)end
  local valid=ok and type(f)=='table' and kinds[f.specialization] and level(f.potential) and level(f.active)
  local provenance='CONFIRMED';local reason
  -- B572 diagnostics only: the read failure's code, never part of any signature.
  local readError=not valid and (not ok and (tostring(f):match('[A-Z][A-Z0-9]*_[A-Z0-9_]+') or 'READ_ERROR') or 'FACTS_INVALID') or nil
  if not valid then
   -- Identity/reference changes are negative facts even when ACTIVE is unreadable.
   -- A failed getter is not an unassigned city and must never erase a known center.
   local identity=ok and type(f)=='table' and kinds[f.specialization] and f.specialization or nil
   local baseFacts
   if not identity and shared.CityProgressionStore and shared.CityProgressionStore.Base then
    local read,base=pcall(shared.CityProgressionStore.Base,pid,c)
    if read and type(base)=='table' and base.owner==pid and base.cityID==id and kinds[base.specialization] then identity=base.specialization;baseFacts=base end
   end
   if old and (identity and identity~=old.specialization or ok and type(f)=='table' and f.token and f.token~=old.token) then old=nil end
   local partial=ok and type(f)=='table' and f or baseFacts or {}
   if not identity or identity~='NONE' and (not level(partial.potential) or (not old or old.provenance=='UNKNOWN') and not level(partial.active))then
    unresolved=unresolved or {};unresolved[id]=identity or 'UNKNOWN'
   end
   if old and old.provenance~='UNKNOWN' then
    local partial=ok and type(f)=='table' and f or {}
    f={specialization=identity or old.specialization,potential=level(partial.potential) and partial.potential or old.potential,
     active=level(partial.active) and partial.active or old.active,token=partial.token or old.token,
     first=partial.first,firstID=old.firstID,firstType=old.firstType}
    provenance='RETAINED';reason='NETWORK_SOURCE_FACTS_UNAVAILABLE'
   else
    f={specialization=identity or 'UNKNOWN',potential=level(partial.potential) and partial.potential or 0,
     active=level(partial.active) and partial.active or 0,token=partial.token,first=partial.first}
    provenance='UNKNOWN';reason='NETWORK_SOURCE_NEVER_CONFIRMED'
   end
  end
  if provenance~='CONFIRMED' then
   out.pending=true;out.factAvailability='MIXED'
   if not out.pendingCityID or id<out.pendingCityID then out.pendingCityID=id;pendingCity=c end
  end
  local row={reference=reference,token=f.token,specialization=f.specialization,potential=f.potential,active=f.active,
   firstID=f.firstID or (f.first and f.first.districtID),firstType=f.firstType or (f.first and f.first.type),
   provenance=provenance,reason=reason}
  -- The Store token, not the old city property, identifies this incarnation.
  if shared.NetworkReception and shared.NetworkReception.Enabled then
   local token=row.token
   if not token and provenance~='CONFIRMED' and shared.CityProgressionStore then
    local ok,value=pcall(shared.CityProgressionStore.ReferenceToken,c)
    if ok then token=value end
   end
   if token then row.reception=shared.NetworkReception.Enabled(pid,id,token)end
  end
  out.cities[id]=row;out.provenance[id]={reference=reference,status=provenance,reason=reason,readError=readError}
 end
 -- One optional display name from the same observation. It never enters the proof signature.
 if pendingCity then
  local named,label=pcall(function()return pendingCity:GetName()end)
  if named and type(label)=='string' and label~='' then out.pendingCityName=label end
 end
 assert(not out.capital or out.cities[out.capital],'NETWORK_CAPITAL_UNAVAILABLE')
 -- Include all endpoints, including international references, without interpreting foreign progression.
 local refs={};local roles=unresolved
 for _,r in ipairs(rows) do
  local op,dp=assert(Players[r.op]),assert(Players[r.dp])
  local o,z=assert(op:GetCities():FindID(r.oc)),assert(dp:GetCities():FindID(r.dc))
  assert(o:GetOwner()==r.op and z:GetOwner()==r.dp,'NETWORK_ENDPOINT_CHANGED')
  local known,u=pcall(function() return op:GetUnits():FindID(r.trader) end)
  assert(not known or u,'NETWORK_TRADER_REMOVED')
  if r.op~=r.dp then
   local readable,war=pcall(function() return op:GetDiplomacy():IsAtWarWith(r.dp) end)
   assert(not readable or war~=true,'NETWORK_ROUTE_AT_WAR')
  end
  refs[#refs+1]=atom(r.trader)..N.Reference(o)..N.Reference(z)
 end
 table.sort(refs);out.routeSignature=atom(routeSignature)..table.concat(refs)
 out.unconfirmedRoles=roles;out.signature=N.Signature(out);return out
end

-- NET-001..008. Only the center's contributed set can be carried back, never
-- its received set. Keep free sources and offers separate until the type-level
-- no-addition test has run. An empty payload can still be a first paid type.
local thresholds={RESEARCH=1,CULTURE=4,INDUSTRY=3}
local function link(rows,id,kind,src)
 local kinds=rows[id] or {};rows[id]=kinds
 local set=kinds[kind] or {};kinds[kind]=set;set[src]=true
end
function N.Relations(pid,rows,input,payload,prior,changed,previous)
 local sources,centers,free,offers,recipients={},{},{},{},{}
 for id,f in pairs(input.cities)do
  local kind=f.specialization
  if f.potential>=1 and kind=='COMMERCE'then centers[id]={}end
  if thresholds[kind] and f.active>=thresholds[kind] and f.potential>=thresholds[kind] then
   sources[id]=kind;link(free,id,kind,id)
  end
 end
 local cap=input.capital
 if cap then
  centers[cap]=centers[cap] or {}
  if sources[cap]then centers[cap][cap]=true end
 end
 for _,r in ipairs(rows)do
  if r.op==pid and r.dp==pid and centers[r.dc] and sources[r.oc]then centers[r.dc][r.oc]=true end
 end
 for hub,set in pairs(centers)do
  for src in pairs(set)do link(free,hub,sources[src],src)end
 end
 for _,r in ipairs(rows)do
  if r.op==pid and r.dp==pid and centers[r.dc]then
   for src in pairs(centers[r.dc])do if r.oc~=src then link(offers,r.oc,sources[src],src)end end
  end
 end
 local cache,dependencies={},{}
 local function content(kind,src)
  if cache[src]==nil then
   local ok,v=pcall(payload,kind,src,input.cities[src])
   cache[src]=ok and v or false
  end
  return cache[src]
 end
 local function best(kind,set)
  local result={}
  for id in pairs(set)do
   if kind=='RESEARCH'then result.level=math.max(result.level or 0,input.cities[id].active)
   else
    local values=content(kind,id)
    if not values then return nil end
    for key,v in pairs(values)do
     result[key]=kind=='CULTURE' and 1 or math.max(result[key] or 0,v)
    end
   end
  end
  return result
 end
 local function adds(id,kind,held,incoming)
  if not held then return true end
  local different=false
  for src in pairs(incoming)do if not held[src]then different=true;break end end
  if not different then return false end
  local reuse=prior and changed
  if kind~='RESEARCH'then
   for _,set in ipairs({held,incoming})do for src in pairs(set)do
    dependencies[src]=true
    if changed and changed[src]then reuse=false end
   end end
  end
  if reuse then return prior[id].adds[kind]end
  local a,b=best(kind,held),best(kind,incoming)
  if not a or not b then return nil end
  for k,v in pairs(b)do if not a[k] or a[k]<v then return true end end
  return false
 end
 local plans,waiting={},false
 for id,f in pairs(input.cities)do
  local plan={enabled=f.reception==true,adds={},pending={}};plans[id]=plan
  for kind in pairs(thresholds)do
   local held=free[id] and free[id][kind]
   local incoming=offers[id] and offers[id][kind]
   local charge=false
   if incoming then
    charge=adds(id,kind,held,incoming)
    if charge==nil then
     plan.pending[kind]=true;waiting=true
    end
   end
   plan.adds[kind]=charge
   if held or plan.enabled and charge then
    recipients[kind]=recipients[kind] or {}
    local set={};recipients[kind][id]=set
    for src in pairs(held or {})do set[src]=true end
    if plan.enabled and charge then
     for src in pairs(incoming)do set[src]=true end
    elseif plan.enabled and charge==nil and previous and previous.references[id]==f.reference then
     -- Only previously accepted links that still exist can carry a retained
     -- source. Consumers own each contribution and its exact city witness.
     local old=(previous.recipients[kind] or {})[id] or {}
     for src in pairs(incoming)do
      if old[src] and previous.references[src]==input.cities[src].reference then set[src]=true end
     end
    end
   end
  end
 end
 return sources,centers,recipients,plans,dependencies,waiting
end
