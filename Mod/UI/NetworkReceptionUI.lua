-- D0076 immediate city action. This type exists only in the production list.
SPCNetworkReceptionUI={PROJECT='PROJECT_SPC_NETWORK_RECEPTION'}
local M=SPCNetworkReceptionUI
local function text(key,...)return Locale.Lookup('LOC_SPC_NETWORK_'..key,...)end
local function tooltip(v)
 local names={}
 for _,kind in ipairs(v.preview)do names[#names+1]=text(kind)end
 local preview=v.pending and text('CHECKING') or text('OFFER',#names>0 and table.concat(names,' / ') or text('NONE'),0-#names)
 return preview..'[NEWLINE][NEWLINE]'..text('ACTION')
end
function M.New(P,send,notify,observer)
 local api={}
 local function view(c)
  if not c or c:GetOwner()~=Game.GetLocalPlayer() or not P.IsTestPlayer(c:GetOwner())then return end
  local shared=ExposedMembers.SPC_P0 or {};local b=shared.NetworkReception
  local k=c:GetOwner()..':'..c:GetID()
  local v=b and b.ready and b.views[k]
  if v and (v.owner~=c:GetOwner() or v.city~=c:GetID() or v.x~=c:GetX() or v.y~=c:GetY())then v=nil end
  return v,k,b,shared.NetworkBridge and shared.NetworkBridge.epoch
 end
 function api.Items(data)
  local v,k,b,epoch=view(data.City)
  local items=data.ProjectItems
  for i=#items,1,-1 do if items[i].Type==M.PROJECT then table.remove(items,i)end end
  if k then observer.Observe(b,k,v)end
  if not v or not epoch then return end
  items[#items+1]={Type=M.PROJECT,Hash=M.PROJECT,Kind='KIND_PROJECT',Index=-1,
   Name=v.enabled and 'LOC_SPC_NETWORK_DISABLE' or 'LOC_SPC_NETWORK_ENABLE',ToolTip=tooltip(v),
   Disabled=false,TurnsLeft=0,Progress=0,Cost=0,IsCurrentProduction=false,IsRepeatable=false,
   Token=v.token,Revision=v.revision,Epoch=epoch,Turn=Game.GetCurrentGameTurn()}
 end
 function api.Before(c,item,queued)
  if not item or item.Type~=M.PROJECT then return true end
  local v,_,_,epoch=view(c)
  if v and not item.Disabled and item.Token==v.token and item.Revision==v.revision
    and epoch==item.Epoch and item.Turn==Game.GetCurrentGameTurn()then
   send(v.owner,PlayerOperations.EXECUTE_SCRIPT,{OnStart='SPC_SetNetworkReception',CityID=v.city,
    Token=v.token,Revision=v.revision,Epoch=epoch,Turn=item.Turn,Enabled=v.enabled and 0 or 1})
  end
  return false
 end
 function api.Publish()
  if not observer.SourceChanged((ExposedMembers.SPC_P0 or {}).NetworkReception)then return end
  local c=UI.GetHeadSelectedCity();local v,k,b=view(c)
  if k and observer.Observe(b,k,v)then notify(c:GetOwner(),c:GetID())end
 end
 function api.Close()observer.Close()end
 return api
end
