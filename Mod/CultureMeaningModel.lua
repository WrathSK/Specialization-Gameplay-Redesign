SPCCultureMeaningModel={K=0.5,Domains={
 {'DISTRICT_CAMPUS','SCIENCE'},{'DISTRICT_INDUSTRIAL_ZONE','PRODUCTION'},
 {'DISTRICT_COMMERCIAL_HUB','GOLD'},{'DISTRICT_HARBOR','GOLD'},{'DISTRICT_ENCAMPMENT','PRODUCTION'},
 {'DISTRICT_HOLY_SITE','FAITH'},{'DISTRICT_NEIGHBORHOOD','FOOD'},
 {'DISTRICT_GOVERNMENT','CULTURE'},{'DISTRICT_DIPLOMATIC_QUARTER','CULTURE'}
}}
local M=SPCCultureMeaningModel
M.WriteYields={'SCIENCE','PRODUCTION','GOLD','FOOD','FAITH','CULTURE'}
function M.Eligible(f)return f.identity=='CULTURE' and f.active>=4 end
-- Floor each domain before summing by yield. The gallery and city share this base.
function M.Plan(f,w,depth)
 local p={status='INACTIVE',active=f.active,count=0,each={},total={},domains={}}
 for _,y in ipairs(M.WriteYields)do p.each[y]=0;p.total[y]=0 end
 if not M.Eligible(f) then return p end
 assert(w and w.hasConfirmed and w.availability=='KNOWN','ME_WORKS_UNKNOWN')
 p.count=w.count
 if p.count==0 then p.status='READY';return p end
 if not depth then p.status='NEEDS_DEPTH';return p end
 return M.ApplyDepth(p,depth)
end
function M.ApplyDepth(p,depth)
 assert(depth.validity=='VERIFIED' and depth.availability=='READY' and depth.value,'ME_DEPTH_UNKNOWN')
 for _,d in ipairs(M.Domains)do
  local raw=depth.value.domains[d[1]]
  local n=0
  if raw then n=assert(raw.value,'ME_TIER_UNKNOWN')end
  local rawEach=M.K*n*(d[2]=='GOLD' and 3 or 1);local each=math.floor(rawEach)
  p.domains[d[1]]={value=n,districtID=raw and raw.districtID,yield=d[2],rawEach=rawEach,each=each}
  p.each[d[2]]=p.each[d[2]]+each
 end
 for y,n in pairs(p.each)do p.total[y]=n*p.count end
 p.status='READY';return p
end

-- Only the 101 city parts can be created. The 92 earlier object effects
-- still need their exact building identities for load and ownership exits.
M.Owned={};M.Retired={};M.Live={};M.CarrierDistrict={}
local function register(list,name)
 list[#list+1]=name
 M.Owned[#M.Owned+1]=name
end
local function retired(suffix,district)
 local name='BUILDING_SPC_MEANING_PROBE_'..suffix
 register(M.Retired,name)
 if district then M.CarrierDistrict[name]=district end
end
local oldBits={SCIENCE=4,GOLD=6,CULTURE=4,PRODUCTION=4,FOOD=3,FAITH=3}
local oldValues={SCIENCE=5,PRODUCTION=10,GOLD=30,FOOD=5,FAITH=5,CULTURE=10}
for _,y in ipairs(M.WriteYields)do
 for bit=0,oldBits[y]-1 do retired(y..'_'..bit)end
 for value=1,oldValues[y]do
  retired(y..'_VALUE_'..value,y=='CULTURE' and 'DISTRICT_THEATER' or nil)
 end
end
retired('CULTURE_SINGLE3')
retired('CULTURE_SINGLE3_SCALE100')
retired('PRODUCTION_SINGLE3')

-- 4096 accepted works x per-yield maxima x the loaded maximum theme factor (3).
-- This is a representation bound, never a benefit cap.
local widths={SCIENCE=16,PRODUCTION=17,GOLD=19,FOOD=16,FAITH=16,CULTURE=17}
local parts={}
for _,y in ipairs(M.WriteYields)do
 parts[y]={}
 for bit=0,widths[y]-1 do
  local name='BUILDING_SPC_MEANING_CITY_'..y..'_'..bit
  parts[y][bit+1]=name
  register(M.Live,name)
 end
end

-- The two supported leaders have no additional player-wide theme multiplier.
function M.ThemeBonuses()
 local bonus={}
 for row in GameInfo.Building_GreatWorks()do
  local id=GameInfo.Buildings[row.BuildingType].Index
  bonus[id]=(bonus[id] or 0)+row.ThemingYieldMultiplier
 end
 return bonus
end

-- Sum the same themed amounts that the gallery attributes to each work.
function M.Attribute(p,w,bonuses)
 p.layout=w.layout;p.hosts={};p.credit={}
 for _,y in ipairs(M.WriteYields)do p.credit[y]=0 end
 for _,item in ipairs(w.works)do
  local host=p.hosts[item.building]
  if not host then
   local bonus=0
   if item.themed then bonus=assert(bonuses[item.building],'ME_THEME_DEFINITION_UNKNOWN')end
   -- A fractional split would need a separate attribution decision.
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

function M.Carriers(credit)
 local want={}
 for _,y in ipairs(M.WriteYields)do
  local n=credit[y]
  for _,name in ipairs(parts[y])do
   if n==0 then break end
   if n%2==1 then want[name]=true end
   n=math.floor(n/2)
  end
  assert(n==0,'ME_CITY_ENCODING_RANGE')
 end
 return want
end
