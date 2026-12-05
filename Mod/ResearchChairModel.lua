-- D0072 Research Guidance (internal name ResearchChair): each eligible ordinary
-- Campus building whose Tier does not exceed L, the highest ACTIVE among this
-- city's current Research network sources, gains Tier base Science. No D, workers
-- or receiver identity participate.
SPCResearchChairModel={}
local M=SPCResearchChairModel
-- Confirmed absence of a complete, unpillaged Campus: zero output for any L.
function M.CampusMissing(v)
 assert(v and v.validity=='VERIFIED' and v.availability=='READY' and v.value,'CHAIR_BUILDINGS_UNKNOWN')
 for _,d in ipairs(v.value.districts) do if d.domain=='DISTRICT_CAMPUS' and d.complete and not d.pillaged then return false end end
 return true
end
function M.Plan(level,v,targets)
 local p={status='INACTIVE',level=level,count=0,total=0,amounts={},rows={}}
 assert(type(level)=='number' and level%1==0 and level>=0 and level<=4,'CHAIR_LEVEL_UNKNOWN')
 if level<1 then return p end
 if not v then p.status='NEEDS_BUILDINGS';return p end
 assert(v.validity=='VERIFIED' and v.availability=='READY' and v.value,'CHAIR_BUILDINGS_UNKNOWN')
 local campus,n=nil,0
 for _,d in ipairs(v.value.districts) do if d.domain=='DISTRICT_CAMPUS' then campus=d;n=n+1 end end
 assert(n<=1,'CHAIR_MULTIPLE_CAMPUSES')
 if not campus or not campus.complete or campus.pillaged then p.status='NO_CAMPUS';return p end
 p.plot=campus.plot;p.status='READY'
 for _,b in ipairs(campus.buildings) do
  local eligible=b.ordinary and b.complete and not b.pillaged
  if eligible then assert(type(b.tier)=='number' and b.reason~='BUILDING_LOCATION_DOMAIN_CONFLICT','CHAIR_TIER_OR_LOCATION_UNKNOWN') end
  eligible=eligible and b.tier>=1 and b.tier<=4
  local amount=eligible and b.tier<=level and b.tier or 0
  if amount>0 then
   assert(targets[b.type],'CHAIR_TARGET_UNSUPPORTED')
   assert(p.amounts[b.type]==nil,'CHAIR_DUPLICATE_BUILDING')
   p.amounts[b.type]=amount;p.count=p.count+1;p.total=p.total+amount
  end
  if not b.type:match('^BUILDING_SPC_') then p.rows[#p.rows+1]={type=b.type,name=b.name,tier=b.tier,
   amount=amount,eligible=eligible,above=eligible and b.tier>level,reason=b.reason,pillaged=b.pillaged} end
 end
 return p
end
