-- D0080. Both city-details and project actions target one published preference.
SPCNetworkReceptionUI={PROJECT='PROJECT_SPC_NETWORK_RECEPTION'}
local M=SPCNetworkReceptionUI
local function text(key,...)return Locale.Lookup('LOC_SPC_NETWORK_'..key,...)end
local function tooltip(v)
 local forecast
 if v.pending or v.costPending then forecast=text('CHECKING')
 else
  -- The current charge, not a hypothetical new offer, is released on pause.
  local kinds=v.enabled and v.charged or v.preview
  local names
  for _,kind in ipairs(kinds)do
   local name=text(kind)
   names=names and text('PAIR',names,name) or name
  end
  if names then forecast=text(v.enabled and 'STOP' or 'OFFER',names)
  else forecast=text(v.enabled and 'NO_EXTRA' or 'NO_OFFER')end
  local amount=#kinds==0 and '0' or (v.enabled and '+' or '-')..#kinds
  forecast=forecast..'[NEWLINE]'..text(#kinds==1 and 'PRICE_ONE' or 'PRICE',amount)
 end
 return forecast..'[NEWLINE][NEWLINE]'..text(v.enabled and 'PAUSE_HELP' or 'ACTION')
end
function M.Action(c,v,epoch,turn)
 return {Type=M.PROJECT,Hash=M.PROJECT,Kind='KIND_PROJECT',Index=-1,
  Name=v.enabled and 'LOC_SPC_NETWORK_DISABLE' or 'LOC_SPC_NETWORK_ENABLE',ToolTip=tooltip(v),
  Disabled=false,TurnsLeft=0,Progress=0,Cost=0,IsCurrentProduction=false,IsRepeatable=false,
  Owner=c:GetOwner(),CityID=c:GetID(),X=c:GetX(),Y=c:GetY(),Token=v.token,Revision=v.revision,
  Epoch=epoch,Turn=turn,ExpectedEnabled=v.enabled}
end
local function view(P,c)
 if not c or c:GetOwner()~=Game.GetLocalPlayer() or not P.IsTestPlayer(c:GetOwner())then return end
 local shared=ExposedMembers.SPC_P0 or {};local b=shared.NetworkReception
 local k=c:GetOwner()..':'..c:GetID()
 local v=b and b.ready and b.views[k]
 if v and (v.owner~=c:GetOwner() or v.city~=c:GetID() or v.x~=c:GetX() or v.y~=c:GetY())then v=nil end
 return v,k,b,shared.NetworkBridge and shared.NetworkBridge.epoch
end
function M.Submit(P,send,c,item)
 local v,_,_,epoch=view(P,c)
 if v and not item.Disabled and item.Owner==v.owner and item.CityID==v.city and item.X==v.x and item.Y==v.y
   and item.Token==v.token and item.Revision==v.revision and item.ExpectedEnabled==v.enabled
   and epoch==item.Epoch and item.Turn==Game.GetCurrentGameTurn()then
  send(v.owner,PlayerOperations.EXECUTE_SCRIPT,{OnStart='SPC_SetNetworkReception',CityID=v.city,
   Token=v.token,Revision=v.revision,Epoch=epoch,Turn=item.Turn,Enabled=v.enabled and 0 or 1})
 end
end
function M.SubmitSelected(P,item)
 M.Submit(P,UI.RequestPlayerOperation,UI.GetHeadSelectedCity(),item)
end
function M.New(P,send,notify,observer)
 local api={}
 function api.Items(data)
  local v,k,b,epoch=view(P,data.City)
  local items=data.ProjectItems
  for i=#items,1,-1 do if items[i].Type==M.PROJECT then table.remove(items,i)end end
  if k then observer.Observe(b,k,v)end
  if not v or not epoch then return end
  items[#items+1]=M.Action(data.City,v,epoch,Game.GetCurrentGameTurn())
 end
 function api.Before(c,item,queued)
  if not item or item.Type~=M.PROJECT then return true end
  M.Submit(P,send,c,item)
  return false
 end
 function api.Publish()
  if not observer.SourceChanged((ExposedMembers.SPC_P0 or {}).NetworkReception)then return end
  local c=UI.GetHeadSelectedCity();local v,k,b=view(P,c)
  if k and observer.Observe(b,k,v)then notify(c:GetOwner(),c:GetID())end
 end
 function api.Close()observer.Close()end
 return api
end
