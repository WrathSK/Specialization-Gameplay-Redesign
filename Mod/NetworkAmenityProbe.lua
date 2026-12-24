-- B579.607 temporary diagnostic. Presence, not a saved counter, determines the next step.
SPCNetworkAmenityProbe={KINDS={'RESEARCH','CULTURE','INDUSTRY'},REQUEST='SPC_NetworkAmenityProbe'}
local M=SPCNetworkAmenityProbe
function M.Rows(P)
 local rows={}
 for _,group in ipairs({'A','B'})do
  local prefix=group=='A' and 'BUILDING_SPC_NETWORK_COST_' or 'BUILDING_SPC_AMENITY_TEST_'
  for _,kind in ipairs(M.KINDS)do
   local row=assert(P.Info('Buildings',prefix..kind),'AMENITY_PROBE_DEFINITION_MISSING')
   rows[#rows+1]={group=group,kind=kind,index=row.Index}
  end
 end
 return rows
end
function M.Present(P,city,rows)
 local out,b,group,mask={},city:GetBuildings(),'NONE',0
 for i,row in ipairs(rows)do
  if P.HasBuilding(b,row.index)then
   group=(group=='NONE' or group==row.group) and row.group or 'MIXED'
   out[#out+1]=row.kind
   mask=mask+2^((i-1)%3)
  end
 end
 return out,group,mask
end
-- Remove oldest first. The active subset distinguishes rising and falling even after reload.
local nextMask={[0]=1,[1]=3,[3]=7,[7]=6,[6]=4,[4]=0}
function M.Step(P,pid,cityID,group,observe)
 assert(P.IsTestPlayer(pid),'AMENITY_PROBE_PLAYER')
 assert(group=='A' or group=='B','AMENITY_PROBE_GROUP')
 local city=assert(Players[pid]:GetCities():FindID(cityID),'AMENITY_PROBE_CITY')
 local rows=M.Rows(P)
 local before,active,mask=M.Present(P,city,rows)
 assert(active=='NONE' or active==group,'AMENITY_PROBE_CONFLICT')
 local target=assert(nextMask[mask],'AMENITY_PROBE_STATE')
 local slot=({[1]=1,[2]=2,[4]=3})[math.abs(target-mask)]
 local row=rows[(group=='A' and 0 or 3)+slot]
 observe('GP_BEFORE',city,group,#before,mask)
 if target>mask then P.CreateBuilding(city:GetBuildQueue(),row.index)
 else P.RemoveBuilding(city:GetBuildings(),row.index)end
 local after,actual,result=M.Present(P,city,rows)
 assert(result==target and actual==(target==0 and 'NONE' or group),'AMENITY_PROBE_READBACK')
 local sample=observe('GP_STEP',city,group,#after,result)
 return #before,#after,sample
end
function M.Metrics(city)
 local function get(method)
  local ok,v=pcall(function()local g=city:GetGrowth();return g[method](g)end)
  if ok and type(v)=='number' then return v end
  return 'NA'
 end
 return {amenityTotal=get('GetAmenities'),amenityNeeded=get('GetAmenitiesNeeded'),
  amenityMood=get('GetHappiness'),amenityEntertainment=get('GetAmenitiesFromEntertainment'),
  amenityGrowth=get('GetHappinessGrowthModifier'),amenityYield=get('GetHappinessNonFoodYieldModifier')}
end
function M.Start(P)
 local ok,trace=pcall(function()include('ExpeditionTrainingDiagnostics');return SPCExpeditionTrainingDiagnostics.New(P,'AMENITY_GAMEPLAY')end)
 local function observe(point,city,group,count,mask)
  local data=M.Metrics(city)
  data.point=point;data.owner=city:GetOwner();data.city=city:GetID()
  data.amenityGroup=group;data.carrierCount=count;data.amenityMask=mask
  if ok and trace then pcall(trace.Record,'NETWORK_AMENITY',data)end
  return data
 end
 GameEvents[M.REQUEST].Add(function(pid,params)
  if type(params)~='table' or type(params.Token)~='string' then return end
  local good,before,after,sample=pcall(M.Step,P,pid,params.CityID,params.Group,observe)
  ExposedMembers.SPC_NetworkAmenityReply={token=params.Token,ok=good,before=good and before or nil,after=good and after or nil,
   sample=sample,error=not good and (tostring(before):match('AMENITY_PROBE_[A-Z]+') or 'NATIVE_ERROR') or nil}
  if not good then print('[SPC][B579][AMENITY] '..tostring(before))end
 end)
 local function boundary(pid,point)
  local view=ExposedMembers.SPC_NetworkAmenityView
  if not view or view.owner~=pid or not view.city or not P.IsTestPlayer(pid)then return end
  local city=Players[pid]:GetCities():FindID(view.city)
  if not city or city:GetOwner()~=pid then return end
  local kinds,group,mask=M.Present(P,city,M.Rows(P))
  observe(point,city,group,#kinds,mask)
 end
 Events.PlayerTurnDeactivated.Add(function(pid)pcall(boundary,pid,'GP_END')end)
 GameEvents.PlayerTurnStarted.Add(function(pid)pcall(boundary,pid,'GP_TURN')end)
end
