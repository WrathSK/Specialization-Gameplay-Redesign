-- B579 isolated amenity probe, Gameplay side. Writes only on an explicit panel
-- click: the selected city steps through 0,1,2,3,0 reception cost carriers.
-- No gameplay rule reads anything from here. Delete this file, its Gameplay line,
-- UI/NetworkAmenityProbe_UI.lua and the panel button when B580 starts; the carriers
-- in Data/NetworkReceptionCost.sql stay.
SPCNetworkAmenityProbe={KINDS={'RESEARCH','CULTURE','INDUSTRY'},REQUEST='SPC_NetworkAmenityProbe'}
local M=SPCNetworkAmenityProbe
function M.Rows(P)
 local rows={}
 for i,kind in ipairs(M.KINDS)do
  local row=assert(P.Info('Buildings','BUILDING_SPC_NETWORK_COST_'..kind),'AMENITY_PROBE_DEFINITION_MISSING')
  rows[i]={kind=kind,index=row.Index}
 end
 return rows
end
function M.Present(P,city,rows)
 local out,b={},city:GetBuildings()
 for _,row in ipairs(rows)do if P.HasBuilding(b,row.index)then out[#out+1]=row.kind end end
 return out
end
function M.Step(P,pid,cityID)
 assert(P.IsTestPlayer(pid),'AMENITY_PROBE_PLAYER')
 local city=assert(Players[pid]:GetCities():FindID(cityID),'AMENITY_PROBE_CITY')
 local rows=M.Rows(P);local before=#M.Present(P,city,rows)
 if before==#rows then
  for _,row in ipairs(rows)do P.RemoveBuilding(city:GetBuildings(),row.index)end
 else
  for _,row in ipairs(rows)do if not P.HasBuilding(city:GetBuildings(),row.index)then
   P.CreateBuilding(city:GetBuildQueue(),row.index);break
  end end
 end
 local after=#M.Present(P,city,rows)
 assert(after==(before==#rows and 0 or before+1),'AMENITY_PROBE_READBACK')
 return before,after
end
function M.Start(P)
 GameEvents[M.REQUEST].Add(function(pid,params)
  if type(params)~='table' or type(params.Token)~='string' then return end
  local ok,before,after=pcall(M.Step,P,pid,params.CityID)
  ExposedMembers.SPC_NetworkAmenityReply={token=params.Token,ok=ok,before=ok and before or nil,after=ok and after or nil,
   error=not ok and (tostring(before):match('AMENITY_PROBE_[A-Z]+') or 'NATIVE_ERROR') or nil}
  if not ok then print('[SPC][B579][AMENITY] '..tostring(before))end
 end)
end
