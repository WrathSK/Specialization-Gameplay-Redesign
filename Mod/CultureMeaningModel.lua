-- The B166 projection uses seven domains. B626 selects nine for its work-level trial.
-- Floor EACH domain before same-yield sum and W; shared by normal writer and isolated DEV fixtures.
SPCCultureMeaningModel={K=0.5,Domains={
 {'DISTRICT_CAMPUS','SCIENCE'},{'DISTRICT_INDUSTRIAL_ZONE','PRODUCTION'},
 {'DISTRICT_COMMERCIAL_HUB','GOLD'},{'DISTRICT_HARBOR','GOLD'},{'DISTRICT_ENCAMPMENT','PRODUCTION'},
 {'DISTRICT_HOLY_SITE','FAITH'},{'DISTRICT_NEIGHBORHOOD','FOOD'}
}}
local M=SPCCultureMeaningModel
-- A category-wide native effect is safe only when the loaded category set is
-- exactly covered by the reviewed resolver. No admission of new Mod works.
-- Metadata is immutable within this game; the caller caches this bounded proof.
function M.RecipientCoverage(P)
 local C=assert(SPCGreatWorkCatalog,'ME_RECIPIENT_CATALOG_UNAVAILABLE')
 local kinds={WRITING=true,MUSIC=true,SCULPTURE=true,PORTRAIT=true,LANDSCAPE=true,RELIGIOUS=true,ARTIFACT=true}
 local out={verified=0,blocked=0,other=0,byCategory={},reasons={}}
 local seen={};local count=0
 for row in GameInfo.GreatWorks()do
  count=count+1;assert(count<=4096,'ME_RECIPIENT_METADATA_LIMIT')
  assert(type(row.GreatWorkType)=='string' and type(row.GreatWorkObjectType)=='string' and not seen[row.GreatWorkType],'ME_RECIPIENT_METADATA_UNKNOWN')
  seen[row.GreatWorkType]=true
  local kind=row.GreatWorkObjectType:gsub('GREATWORKOBJECT_','')
  if kinds[kind] then
   local meta,reason=C.Resolve(P,row.GreatWorkType)
   if meta and meta.category==row.GreatWorkObjectType then
    out.verified=out.verified+1;out.byCategory[kind]=(out.byCategory[kind] or 0)+1
   else
    out.blocked=out.blocked+1
    if #out.reasons<3 then out.reasons[#out.reasons+1]=row.GreatWorkType..':'..tostring(reason or 'CATEGORY_METADATA')end
   end
  else out.other=out.other+1 end
 end
 assert(count>0 and out.verified>0,'ME_RECIPIENT_METADATA_EMPTY')
 out.status=out.blocked==0 and 'VERIFIED_LOADED_SET' or 'BLOCKED_LOADED_SET'
 return out
end
M.WriteYields={'SCIENCE','PRODUCTION','GOLD','FOOD','FAITH','CULTURE'}
M.CultureDeferred=true -- Only the original Great Work object writer is restricted.
M.ActiveWriteYields={'SCIENCE','PRODUCTION','GOLD','FOOD','FAITH'}
local function integer(n)return type(n)=='number' and n>=0 and n<math.huge and n%1==0 end
function M.Eligible(f)return f.identity=='CULTURE' and f.active>=4 end
function M.Plan(f,w,depth,trial)
 local p={status='INACTIVE',active=f.active,count=0,each={},total={},domains={}}
 for _,y in ipairs({'FOOD','PRODUCTION','GOLD','SCIENCE','CULTURE','FAITH'})do p.each[y]=0;p.total[y]=0 end
 if not M.Eligible(f) then return p end
 assert(w and w.hasConfirmed and w.availability=='KNOWN' and integer(w.count),'ME_WORKS_UNKNOWN')
 if not trial then assert(w.modifierExcludedCount==0 and w.unknownCategoryCount==0,'ME_FIXTURE_UNSUPPORTED_WORK')end
 p.count=w.count;p.status='NEEDS_DEPTH';if not depth then return p end
 assert(depth.validity=='VERIFIED' and depth.availability=='READY' and depth.value,'ME_DEPTH_UNKNOWN')
 for _,d in ipairs(trial and trial.domains or M.Domains)do
  local raw=depth.value.domains[d[1]]
  local n=0
  if raw then n=assert(raw.value,'ME_TIER_UNKNOWN')end
  assert(integer(n),'ME_DEPTH_INVALID')
  local rawEach=M.K*n*(d[2]=='GOLD' and 3 or 1);local each=math.floor(rawEach)
  p.domains[d[1]]={value=n,districtID=raw and raw.districtID,yield=d[2],rawEach=rawEach,each=each}
  p.each[d[2]]=p.each[d[2]]+each
 end
 for y,n in pairs(p.each)do p.total[y]=n*p.count end
 if trial then trial.attribute(p,w)end
 p.status='READY';return p
end
-- Half-unit encoding is an exact technical bound, never a quantization policy.
M.ProbeBits={SCIENCE=4,GOLD=6,CULTURE=4,PRODUCTION=4,FOOD=3,FAITH=3};M.ProbeScale={SCIENCE=2,GOLD=2,CULTURE=1,PRODUCTION=1,FOOD=1,FAITH=1};M.Owned={}
for _,y in ipairs({'SCIENCE','GOLD','CULTURE'})do for bit=0,M.ProbeBits[y]-1 do
 M.Owned[#M.Owned+1]='BUILDING_SPC_MEANING_PROBE_'..y..'_'..bit
end end
-- Legacy Culture candidates remain exact withdrawal metadata, not normal final values.
M.Variants={'SPLIT','SINGLE3','SINGLE3_SCALE100'}
M.VariantParts={
 SINGLE3={name='BUILDING_SPC_MEANING_PROBE_CULTURE_SINGLE3',amount=3},
 SINGLE3_SCALE100={name='BUILDING_SPC_MEANING_PROBE_CULTURE_SINGLE3_SCALE100',amount=3,scalingFactor=100}
}
for _,variant in ipairs(M.Variants)do
 local part=M.VariantParts[variant];if part then M.Owned[#M.Owned+1]=part.name end
end
-- Ten additional integer pieces. Existing S/G definitions and all sixteen old
-- IDs stay stable, including inert Culture candidates for saved-effect cleanup.
for _,y in ipairs({'PRODUCTION','FOOD','FAITH'})do for bit=0,M.ProbeBits[y]-1 do
 M.Owned[#M.Owned+1]='BUILDING_SPC_MEANING_PROBE_'..y..'_'..bit
end end
-- Fixed B160 controls retain the exact old pieces as negative evidence.
-- Production's model projection uses one FINAL per-work value, never these bits.
M.DiagnosticSingle3={name='BUILDING_SPC_MEANING_PROBE_PRODUCTION_SINGLE3',amount=3}
M.Owned[#M.Owned+1]=M.DiagnosticSingle3.name
M.ProductionValues={}
for amount=1,10 do
 local part={name='BUILDING_SPC_MEANING_PROBE_PRODUCTION_VALUE_'..amount,amount=amount}
 M.ProductionValues[amount]=part;M.Owned[#M.Owned+1]=part.name
end
-- Reuse the verified Production directory; append only the other exact values.
M.FinalLimits={SCIENCE=5,PRODUCTION=10,GOLD=30,FOOD=5,FAITH=5,CULTURE=10}
M.FinalValues={PRODUCTION=M.ProductionValues};M.CarrierDistrict={}
for _,y in ipairs(M.WriteYields)do if y~='PRODUCTION' then
 local values={};M.FinalValues[y]=values
 for amount=1,M.FinalLimits[y]do
  local part={name='BUILDING_SPC_MEANING_PROBE_'..y..'_VALUE_'..amount,amount=amount}
  values[amount]=part;M.Owned[#M.Owned+1]=part.name
  -- A real host delta from the failed B155 CityCenter Culture candidate.
  -- This is a technical gate, not permission to remove or compensate HD yields.
  if y=='CULTURE' then M.CarrierDistrict[part.name]='DISTRICT_THEATER' end
 end
end end
function M.Parts(y,amount)
 assert(not M.CultureDeferred or y~='CULTURE' or amount==0,'ME_CULTURE_DEFERRED')
 local limit=assert(M.FinalLimits[y],'ME_PROBE_YIELD')
 assert(integer(amount) and amount<=limit,'ME_ENCODING_RANGE')
 return amount==0 and {} or {M.FinalValues[y][amount].name}
end
M.DiagnosticExpected={BASELINE=0,SINGLE1=1,CLEAR1=0,SINGLE2=2,PAIR12=3,REMAIN2=2,SINGLE3=3,OFF=0}

-- One immutable catalogue per loaded game. The trial supports the same two
-- test leaders as RuntimeCore. Neither has a player-wide theming modifier.
function M.WorkProjection()
 local t={domains={},live={},parts={},bonus={}}
 for i,d in ipairs(M.Domains)do t.domains[i]=d end
 t.domains[#t.domains+1]={'DISTRICT_GOVERNMENT','CULTURE'}
 t.domains[#t.domains+1]={'DISTRICT_DIPLOMATIC_QUARTER','CULTURE'}
 -- Existing transport limit (4096) x domain maxima x the loaded maximum
 -- factor (3). This is a representation bound, never a benefit cap.
 local widths={SCIENCE=16,PRODUCTION=17,GOLD=19,FOOD=16,FAITH=16,CULTURE=17}
 for _,y in ipairs(M.WriteYields)do
  local parts={};t.parts[y]=parts
  for bit=0,widths[y]-1 do
   local name='BUILDING_SPC_MEANING_CITY_'..y..'_'..bit
   parts[bit+1]=name;t.live[#t.live+1]=name
  end
 end
 function t.load()
  local bonus={}
  for row in GameInfo.Building_GreatWorks()do
   local id=GameInfo.Buildings[row.BuildingType].Index
   bonus[id]=(bonus[id] or 0)+row.ThemingYieldMultiplier
  end
  t.bonus=bonus
 end
 function t.attribute(p,w)
  p.layout=w.layout;p.hosts={};p.credit={}
  for _,y in ipairs(M.WriteYields)do p.credit[y]=0 end
  for _,item in ipairs(w.works)do
   local host=p.hosts[item.building]
   if not host then
    local bonus=0
    if item.themed then bonus=assert(t.bonus[item.building],'ME_THEME_DEFINITION_UNKNOWN')end
    -- All supported native percentages are whole multiples of 100. A
    -- fractional per-work split would need a separate attribution decision.
    assert(bonus%100==0,'ME_THEME_ALLOCATION_UNSUPPORTED')
    host={bonus=bonus,works={},each={},total={}};p.hosts[item.building]=host
    for _,y in ipairs(M.WriteYields)do
     host.each[y]=p.each[y]*(1+bonus/100);host.total[y]=0
    end
   end
   host.works[item.id]={slot=item.slot,type=item.type}
   for _,y in ipairs(M.WriteYields)do
    host.total[y]=host.total[y]+host.each[y]
    p.credit[y]=p.credit[y]+host.each[y]
   end
  end
 end
 function t.carriers(credit)
  local want={}
  for _,y in ipairs(M.WriteYields)do
   local n=credit[y]
   for _,name in ipairs(t.parts[y])do
    if n==0 then break end
    if n%2==1 then want[name]=true end
    n=math.floor(n/2)
   end
   assert(n==0,'ME_CITY_ENCODING_RANGE')
  end
  return want
 end
 return t
end
