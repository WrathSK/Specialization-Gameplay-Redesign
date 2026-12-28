-- D0076-78. Gameplay owns the preference and exactly three transient costs.
-- A saved value identifies an E2 city, not a remembered network or a price.
include('RuntimeWork')
SPCNetworkReception={REQUEST='SPC_SetNetworkReception',Kinds={'RESEARCH','CULTURE','INDUSTRY'}}
local M=SPCNetworkReception
local function key(pid,id)return pid..':'..id end
function M.Start(P,shared)
 local store,bridge=shared.CityProgressionStore,shared.NetworkBridge
 local data={views={},errors={},revision=0,ready=false};shared.NetworkReception=data
 local names,defs,owned={},{},{}
 for i,kind in ipairs(M.Kinds)do names[i]='BUILDING_SPC_NETWORK_COST_'..kind end
 data.Enabled=store.ReceptionEnabled
 local function definitions()
  if #defs==3 then return end
  for i,name in ipairs(names)do
   local row=assert(P.Info('Buildings',name),'RECEPTION_COST_MISSING')
   assert((row.InternalOnly==1 or row.InternalOnly==true) and row.PrereqDistrict=='DISTRICT_CITY_CENTER','RECEPTION_COST_INVALID')
   owned[row.Index]=true;defs[i]=row.Index
  end
 end
 local health=SPCRuntimeWork.NativeHealth(P,shared,data,function(id)return owned[id]==true end,function(scope)data.MarkAudit(scope)end)
 local function publish(pid,c,token,enabled,plan,actual,pending)
  local id=c:GetID();local k=key(pid,id);local old=data.views[k]
  local preview,charged={},{}
  for _,kind in ipairs(M.Kinds)do
   if plan and plan.adds[kind]then preview[#preview+1]=kind end
   if actual and actual[kind]then charged[#charged+1]=kind end
  end
  local x,y=c:GetX(),c:GetY()
  local signature=table.concat({token,tostring(enabled),tostring(pending),table.concat(preview,','),table.concat(charged,','),x,y},'/')
  if old and old.signature==signature then return end
  data.revision=data.revision+1
  data.views[k]={owner=pid,city=id,x=x,y=y,token=token,enabled=enabled,preview=preview,charged=charged,
   pending=pending,revision=data.revision,signature=signature}
  ExposedMembers.SPC_RuntimeUIRevision=(ExposedMembers.SPC_RuntimeUIRevision or 0)+1
 end
 local function reconcile(pid,c)
  local id=c:GetID()
  local token=assert(store.ReferenceToken(c),'RECEPTION_TOKEN_UNKNOWN')
  local enabled=data.Enabled(pid,id,token)
  local plan=bridge.ReceptionPlan(pid,c)
  if not (plan.available or plan.negativeOnly) or plan.token~=token or plan.enabled~=enabled then plan=nil end
  local previous=data.views[key(pid,id)]
  local buildings=c:GetBuildings();local actual={}
  local function current()
   assert(c:GetOwner()==pid and store.ReferenceToken(c)==token and data.Enabled(pid,id,token)==enabled,'RECEPTION_REFERENCE_CHANGED')
  end
  for i,kind in ipairs(M.Kinds)do
   local index=defs[i];local yes=P.HasBuilding(buildings,index)
   assert(type(yes)=='boolean','RECEPTION_COST_UNKNOWN')
   -- Save the switch immediately. Without a usable plan, keep the installed
   -- costs with the effects. Closing needs no per-type offer comparison.
   local lost=plan and plan.negativeOnly and previous and previous.token==token and previous.enabled and plan.adds[kind]==false
   if plan and (not enabled or not plan.pending[kind] and (plan.available or lost))then
    local want=enabled and plan.adds[kind]==true
    if want~=yes then
     current()
     local returned,err=pcall(want and health.Create or health.Remove,c,index)
     assert(P.HasBuilding(buildings,index)==want,returned and 'RECEPTION_COST_UNCONFIRMED' or err)
     yes=want
    end
   end
   actual[kind]=yes
  end
  current()
  publish(pid,c,token,enabled,plan,actual,not plan or not plan.available or next(plan.pending)~=nil)
  -- Other kinds can settle independently. A failed price must keep this
  -- delivery open while enabled. Closing the switch needs no price.
  if enabled and plan and plan.failures then
   local _,failure=next(plan.failures)
   error(failure,0)
  end
 end
 local function audit(scope,taking)
  if scope and scope.player and shared.NetworkIsolation and shared.NetworkIsolation.Active(scope.player)then return true end
  definitions()
  local result=SPCRuntimeWork.AuditCities(P,scope,data.errors,reconcile,taking)
  if not scope or not scope.city then
   for k,v in pairs(data.views)do
    if SPCRuntimeWork.Player(scope,v.owner) and not Players[v.owner]:GetCities():FindID(v.city)then data.views[k]=nil end
   end
  end
  return result
 end
 data.Audit,data.MarkAudit,data.FlushAudit,data.AcceptFact=SPCRuntimeWork.NewAudit(P,shared,data,'NetworkReception',audit,{receipts=true})
 function data.Set(pid,p)
  assert(data.ready and P.IsTestPlayer(pid) and type(p)=='table' and type(p.CityID)=='number','RECEPTION_INVALID_REQUEST')
  assert(not data.busy and not (shared.NetworkIsolation and shared.NetworkIsolation.Active(pid)),'RECEPTION_BUSY')
  local id=p.CityID;local v=assert(data.views[key(pid,id)],'RECEPTION_VIEW_UNKNOWN')
  local c=assert(Players[pid]:GetCities():FindID(id),'RECEPTION_CITY_MISSING')
  assert(c:GetOwner()==pid and c:GetX()==v.x and c:GetY()==v.y and v.token==p.Token and v.revision==p.Revision
   and bridge.epoch==p.Epoch and p.Turn==Game.GetCurrentGameTurn(),'RECEPTION_STALE_REQUEST')
  local f=shared.EffectiveFacts.Read(pid,c)
  assert(f.token==v.token and store.ReferenceToken(c)==v.token and data.Enabled(pid,id,v.token)==v.enabled,'RECEPTION_TARGET_CHANGED')
  assert(p.Enabled==0 or p.Enabled==1,'RECEPTION_SWITCH_VALUE')
  local enabled=p.Enabled==1
  if enabled==v.enabled then return end
  store.SetReception(c,v.token,enabled)
  assert(c:GetOwner()==pid and store.ReferenceToken(c)==v.token,'RECEPTION_OWNER_CHANGED')
  -- Publication drives dependent effects through the existing ordered fact drain.
  -- The ordered proof also reconciles the price. If no topology exists yet,
  -- publish the preference now and wait for the first confirmed proof.
  if not bridge.SwitchChanged(pid,id,v.token,enabled)then data.Audit({player=pid,city=id})end
 end
 GameEvents[M.REQUEST].Add(function(pid,p)
  local ok,err=pcall(data.Set,pid,p)
  if not ok then
   data.requestError=tostring(err):sub(1,180)
   print('[SPC][NETWORK_RECEPTION] '..data.requestError)
   if P.IsTestPlayer(pid) and type(p)=='table' and type(p.CityID)=='number'then data.MarkAudit({player=pid,city=p.CityID})end
  else data.requestError=nil end
 end)
 store.RegisterExit('NetworkReception',function(c,loss)
  assert(store.IsExitTarget(c,loss),'EXIT_NOT_CONFIRMED')
  local token=store.ReferenceToken(c)
  store.SetReception(c,token,false,loss)
  for k,v in pairs(data.views)do
   if v.owner==loss.origin.owner and v.token==token then data.views[k]=nil;data.revision=data.revision+1 end
  end
  store.RemoveOwned(c,loss,names)
 end)
 store.RegisterReturn('NetworkReception',function(pid,c)data.MarkAudit({player=pid,city=c:GetID()})end)
 SPCRuntimeWork.StartReady(P,shared,'NetworkReception',function()data.ready=true;data.Audit()end,true)
end
