-- D0049: current collection diversity, never historical accumulation.
SPCCultureInspirationModel={PercentPerEra=3,MaxEras=8,Owned={}}
local M=SPCCultureInspirationModel
for e=1,M.MaxEras do M.Owned[e]='BUILDING_SPC_INSPIRATION_ERA_'..e end
local function integer(v)return type(v)=='number' and v>=0 and v<math.huge and v%1==0 end
function M.Eligible(f)return f.identity=='CULTURE' and f.active>=4 end
function M.Plan(f,w)
 local out={status='INACTIVE',active=f.active,eras=0,percent=0}
 if not M.Eligible(f) then return out end
 assert(w and w.hasConfirmed and w.availability=='KNOWN','INSP_COLLECTION_UNKNOWN')
 assert(integer(w.eraCount) and w.eraCount<=M.MaxEras,'INSP_ERA_RANGE_UNKNOWN')
 out.status='READY';out.eras=w.eraCount;out.percent=M.PercentPerEra*out.eras
 out.carrier=M.Owned[out.eras]
 return out
end
