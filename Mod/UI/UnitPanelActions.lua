if not SPCIdentityEqual then include('IdentityEqual')end
local sameIdentity=SPCIdentityEqual.Same
include('RuntimeCore')
local P=SPCP0
local parent,pending,pendingMeta,elapsed,unitKey,feedback
local view,viewToken,viewMeta,viewRequestedAt,viewPort
local clock=0;local dirty=true;local hooks={};local renderKey;local revision;local backend;local backendVersion
local renderDirty=true;local pumping=false;local stopped=false;local pump;local causeVersion=0
local function signal()causeVersion=causeVersion+1;dirty=true end
local function clearView()
 local m=viewMeta;viewToken=nil;viewMeta=nil
 if m then pcall(m.discard,m.owner,m.token)end
end
local function clearAction()
 local m=pendingMeta;pending=nil;pendingMeta=nil
 if m then pcall(m.discard,m.owner,m.token)end
end
local function sameChannel(m)
 local shared=ExposedMembers.SPC_P0
 return shared==m.backend and shared.Version==P.VERSION and shared.PlayerActionReplies==m.channel
  and m.channel.epoch==m.epoch and m.channel.version==P.VERSION
  and m.channel.Has==m.has and m.channel.Take==m.take and m.channel.Discard==m.discard
end
local function sameViewChannel(m)
 local shared=ExposedMembers.SPC_P0
 return shared==m.backend and shared.Version==P.VERSION and shared.PlayerActionReplies==m.parent
  and m.parent.Views==m.channel and m.channel.epoch==m.epoch and m.channel.version==P.VERSION
  and m.channel.scope=='UNIT_VIEW'and m.channel.Has==m.has
  and m.channel.Take==m.take and m.channel.Discard==m.discard
end
local function viewReady()
 local m=viewMeta;if not viewToken or not m then return false end
 if not sameViewChannel(m)then return true end
 local ok,value=pcall(m.has,m.owner,m.token);return not ok or value==true
end
local function consumeView(u)
 local m=viewMeta;if not m or not viewReady()then return end
 local ok,row=false,nil
 if sameViewChannel(m)then ok,row=pcall(m.take,m.owner,m.token)end
 if not sameIdentity(viewMeta,m)then return end
 clearView() -- a native selection read must not keep an old expected reply alive
 local v=ok and type(row)=='table'and getmetatable(row)==nil and row.view
 if type(v)~='table'or getmetatable(v)~=nil then view=nil;return end
 if row.owner~=m.owner or row.unitID~=m.unitID or row.token~=m.token
  or row.action~='UNIT_ACTION_VIEW'or row.epoch~=m.epoch or row.version~=P.VERSION
  or v.owner~=m.owner or v.unitID~=m.unitID or v.token~=m.token then view=nil;return end
 local valid=v.owner==u:GetOwner()and v.unitID==u:GetID()
  and v.turn==Game.GetCurrentGameTurn()and v.x==u:GetX()and v.y==u:GetY()
  and not stopped and sameViewChannel(m)and not pending and viewMeta==nil
 view=valid and v or nil
end
local function actionReady()
 local m=pendingMeta;if not pending or not m then return false end
 if not sameChannel(m)then return true end -- one explicit invalidation, never replay
 local ok,value=pcall(m.has,m.owner,m.token);return not ok or value==true
end
local function actionText(code)return Locale.Lookup('LOC_SPC_UNIT_ACTION_'..code)end
local function dismiss()Controls.ActionWarning:SetHide(true)end
-- Independent of the reparented unit buttons. The source unit may already be gone.
local function warn(code)
 local message=actionText(code)
 Controls.ActionWarningText:SetText(message)
 Controls.ActionWarning:SetHide(false)
 return message
end
local function consumeAction()
 local m=pendingMeta;if not m or not actionReady()then return false end
 local localOwner=Game.GetLocalPlayer()
 local ok,row=false,nil
 if sameChannel(m)and localOwner==m.owner then ok,row=pcall(m.take,m.owner,m.token)end
 local valid=ok and type(row)=='table'and row.owner==m.owner and row.token==m.token
  and row.action==m.action and row.unitID==m.unitID and row.epoch==m.epoch
  and row.version==P.VERSION and type(row.text)=='string'and not stopped and sameChannel(m)
 clearAction() -- release before controls/notify can reenter
 if stopped or localOwner~=m.owner then return true end
 if valid then
  feedback=row.text
  local outcome=row.outcome
  if outcome.status=='REJECTED'then warn(outcome.reason)
  elseif outcome.status=='HELD'then warn('UNCONFIRMED')
  elseif outcome.status=='BUSY'then warn('BUSY')end
 else feedback=warn('UNCONFIRMED')end
 ExposedMembers.SPC_UnitPanelStatus=feedback
 if valid then print('[SPC][B045][PANEL_RESULT] '..feedback)end
 view=nil;clearView();dirty=true
 return true
end
local function current()
 local pid=Game.GetLocalPlayer();if not P.IsTestPlayer(pid) then return nil end
 local u=UI.GetHeadSelectedUnit();if not u or u:GetOwner()~=pid then return nil end
 local row=GameInfo.Units[u:GetType()]
 if row and (row.UnitType=='UNIT_SETTLER' or P.CrewBase(row.UnitType)~=nil) then return u,row.UnitType end
end
local function preview(u)
 local s=ExposedMembers.SPC_P0 or {};local p=s.UnitActionPreview
 if p and p.owner==u:GetOwner() and p.unitID==u:GetID() and p.turn==Game.GetCurrentGameTurn()
  and p.x==u:GetX() and p.y==u:GetY() then return p end
end
-- Raw responses remain in SPC_UnitPanelStatus/log; tooltips use structured views.
local function crewView(u)
 if view and view.owner==u:GetOwner() and view.unitID==u:GetID()
  and view.turn==Game.GetCurrentGameTurn() and view.x==u:GetX() and view.y==u:GetY() then return view end
end
local function readView(u)
 if stopped then return end
 if pending then dirty=false;return end
 local shared=ExposedMembers.SPC_P0
 if not shared or shared.Version~=P.VERSION then dirty=false;view=nil;clearView();return end
 if dirty then view=nil;clearView()end
 consumeView(u)
 if stopped then return end
 if not viewToken and dirty then
  dirty=false
  local owner,id=u:GetOwner(),u:GetID()
  if stopped then return end
  shared=ExposedMembers.SPC_P0
  local parent=shared and shared.PlayerActionReplies;local channel=parent and parent.Views
  if not shared or shared.Version~=P.VERSION or not channel or channel.version~=P.VERSION
   or channel.scope~='UNIT_VIEW'or type(channel.epoch)~='number'or type(channel.Has)~='function'
   or type(channel.Take)~='function'or type(channel.Discard)~='function'then return end
  ExposedMembers.SPC_P0_UISequence=(ExposedMembers.SPC_P0_UISequence or 0)+1
  viewToken=P.VERSION..':VIEW:'..ExposedMembers.SPC_P0_UISequence;viewRequestedAt=clock
  viewPort=channel -- this request already observes the new endpoint; do not resample it next publish
  viewMeta={owner=owner,unitID=id,token=viewToken,backend=shared,parent=parent,
   channel=channel,epoch=channel.epoch,has=channel.Has,take=channel.Take,discard=channel.Discard}
  local attempt=viewMeta
  local ok=pcall(UI.RequestPlayerOperation,owner,PlayerOperations.EXECUTE_SCRIPT,
   {OnStart='SPC_P0_Request',Action='UNIT_ACTION_VIEW',UnitID=id,Token=viewToken,
    ReplyChannel='UNIT_VIEW',ReplyEpoch=channel.epoch})
  if stopped or not sameIdentity(viewMeta,attempt)then return end
  if not ok then clearView();view=nil else consumeView(u)end
 end
end

local function number(n) return tostring(n):gsub('%.0+$','') end
local function crewTips(v)
 if v and v.prepared then
  local previewText=Locale.Lookup('LOC_SPC_CREW_BASE_PREVIEW',v.amount,v.baseInput,v.baseUnused)
  local confirmText=Locale.Lookup('LOC_SPC_CREW_BASE_CONFIRM',v.baseInput)
  return Locale.Lookup('LOC_SPC_UNIT_CREW_PREVIEW',Locale.Lookup(v.targetName),number(v.progress),number(v.cost),previewText),
   Locale.Lookup('LOC_SPC_UNIT_CREW_CONFIRM',confirmText)
 end
 if v and v.legal then
  return Locale.Lookup('LOC_SPC_UNIT_CREW_READY',Locale.Lookup('LOC_SPC_CREW_BASE_READY',v.amount))
 end
 return Locale.Lookup('LOC_SPC_UNIT_CREW_SITE')
end
local investmentNames={
 RESEARCH='LOC_SPC_INST_RESEARCH',CULTURE='LOC_SPC_INST_CULTURE',
 COMMERCE='LOC_SPC_INST_COMMERCE',INDUSTRY='LOC_SPC_INST_INDUSTRY',
 GOVERNMENT='LOC_SPC_UNIT_INVEST_GOVERNMENT',MILITARY='LOC_SPC_UNIT_INVEST_MILITARY',
}
local function investmentTips(v)
 if v and v.prepared then
  local nameKey=investmentNames[v.specialization]
  local name=nameKey and Locale.Lookup(nameKey) or v.specialization
  return Locale.Lookup('LOC_SPC_UNIT_INVEST_PREVIEW',name,v.potential,v.nextPotential),
   Locale.Lookup('LOC_SPC_UNIT_INVEST_CONFIRM',v.nextPotential)
 end
 if v and v.legal then return Locale.Lookup('LOC_SPC_UNIT_INVEST_READY',v.potential,v.nextPotential) end
 if v and v.reason and v.reason:find('POTENTIAL_CAP_4',1,true) then return Locale.Lookup('LOC_SPC_UNIT_INVEST_FULL') end
 if v and v.reason and (v.reason:find('HELD',1,true) or v.reason:find('PENDING',1,true) or v.reason:find('RESERVED',1,true)) then
  return Locale.Lookup('LOC_SPC_UNIT_INVEST_PENDING')
 end
 return Locale.Lookup('LOC_SPC_UNIT_INVEST_SITE')
end
local function dispatch(confirm)
 if stopped then return end
 if stopped or pending then return end
 local u,kind=current();if not u then return end
 local p=preview(u)
 do
  local v=crewView(u)
  if not v or not v.legal then return end
  if not confirm and v.prepared then return end -- Preview click is intentionally inert.
  if confirm and (not v.prepared or not p or p.token~=v.planToken) then return end
 end
 if confirm and not p then return end
 ExposedMembers.SPC_P0_UISequence=(ExposedMembers.SPC_P0_UISequence or 0)+1
 local owner,id,turn=u:GetOwner(),u:GetID(),Game.GetCurrentGameTurn()
 if stopped then return end
 local shared=ExposedMembers.SPC_P0;local channel=shared and shared.PlayerActionReplies
 if not shared or shared.Version~=P.VERSION or not channel or channel.version~=P.VERSION
  or channel.scope~='UNIT_ACTION'or type(channel.epoch)~='number'or type(channel.Has)~='function'
  or type(channel.Take)~='function'or type(channel.Discard)~='function'then
  ExposedMembers.SPC_UnitPanelStatus=warn('NOT_SENT');return
 end
 dismiss();clearView()
 pending=P.VERSION..':PANEL:'..turn..':'..ExposedMembers.SPC_P0_UISequence;elapsed=0;renderDirty=true
 local action=confirm and 'UNIT_ACTION_CONFIRM'or 'UNIT_ACTION_PREPARE'
 pendingMeta={owner=owner,unitID=id,token=pending,action=action,backend=shared,channel=channel,
  epoch=channel.epoch,has=channel.Has,take=channel.Take,discard=channel.Discard}
 local attempt=pendingMeta
 local ok,err=pcall(UI.RequestPlayerOperation,owner,PlayerOperations.EXECUTE_SCRIPT,
  {OnStart='SPC_P0_Request',Action=action,UnitID=id,Token=pending,PlanToken=p and p.token,
   ReplyChannel='UNIT_ACTION',ReplyEpoch=channel.epoch})
 if stopped or not sameIdentity(pendingMeta,attempt)then return end -- an older send cannot clear a later action
 if ok then feedback=actionText('PROCESSING')
 else
  clearAction()
  print('[SPC][B043][PANEL_ERROR] '..tostring(err))
  feedback=warn('UNCONFIRMED');ExposedMembers.SPC_UnitPanelStatus=feedback
 end
end
local function refresh()
 if not parent then
  parent=ContextPtr:LookUpControl('/InGame/UnitPanel/StandardActionsStack')
  if parent then Controls.ActionGroup:ChangeParent(parent)
  else ExposedMembers.SPC_UnitPanelStatus='UNIT_PANEL_STACK_NOT_FOUND';dirty=false;return end
 end
 local acknowledged=consumeAction() -- a completed source unit may already be gone
 if stopped then return end
 local u,kind=current();local key=u and (u:GetOwner()..':'..u:GetID()..':'..u:GetX()..':'..u:GetY()..':'..Game.GetCurrentGameTurn())
 if stopped then return end
 if unitKey~=key then
  unitKey=key;if not acknowledged then feedback=nil end;view=nil;clearView();dirty=true
 end
 local visible=u~=nil and UI.GetInterfaceMode()==InterfaceModeTypes.SELECTION
 if not visible then
  if renderKey~=false then Controls.ActionGroup:SetHide(true);renderKey=false;parent:CalculateSize();parent:ReprocessAnchoring() end
  dirty=false;return
 end
 if renderKey==false or renderKey==nil then Controls.ActionGroup:SetHide(false) end
 if visible then
  local invest=kind=='UNIT_SETTLER';local icon=invest and 'ICON_SPC_RAW_INVEST_PREPARE' or 'ICON_SPC_RAW_CREW_PREPARE'
  local confirmIcon=invest and 'ICON_SPC_RAW_INVEST_CONFIRM' or 'ICON_SPC_RAW_CREW_CONFIRM'

  readView(u)
  if stopped then return end
  local selected=UI.GetHeadSelectedUnit()
  if not selected or selected:GetOwner()~=u:GetOwner()or selected:GetID()~=u:GetID()or selected:GetX()~=u:GetX()or selected:GetY()~=u:GetY()or selected:GetType()~=u:GetType()then
   view=nil;clearView();dirty=true;Controls.ActionGroup:SetHide(true);renderKey=false;return
  end
  if stopped then return end
  local v=crewView(u);local a,b
  if invest then a,b=investmentTips(v) else a,b=crewTips(v) end
  local confirmed=v and v.prepared and preview(u) and preview(u).token==v.planToken
  local newKey=icon..'|'..a..'|'..tostring(b)..'|'..tostring(confirmed)..'|'..tostring(pending~=nil)
  if newKey==renderKey then return end;renderKey=newKey
  Controls.PrepareIcon:SetIcon(icon,38);Controls.ConfirmIcon:SetIcon(confirmIcon,38)
  -- The group grows to the left only when a matching confirmation exists.
  -- Keep Prepare at the right edge; Confirm never replaces the first-click hitbox.
  Controls.ActionGroup:SetSizeX(confirmed and 90 or 44)
  Controls.ActionSlot:SetSizeX(confirmed and 93 or 47)
  Controls.PrepareButton:SetOffsetX(confirmed and 46 or 0);Controls.ConfirmButton:SetOffsetX(0)
  Controls.PrepareButton:SetToolTipString(a);Controls.ConfirmButton:SetToolTipString(b or Locale.Lookup(invest and 'LOC_SPC_UNIT_INVEST_CONFIRM_TITLE' or 'LOC_SPC_UNIT_CREW_CONFIRM_TITLE'))
  Controls.ConfirmButton:SetHide(not confirmed)
  Controls.PrepareButton:SetDisabled(pending~=nil)
  Controls.ConfirmButton:SetDisabled(pending~=nil)
 end
 parent:CalculateSize();parent:ReprocessAnchoring()
end
-- The existing timeout releases the slot and shows one warning at the threshold.
-- No game reads, reply polling, panel refresh, request or retry on ticks.
local function tick(dt)
 clock=clock+dt
 if pending then
  elapsed=elapsed+dt
  if elapsed>10 then
   clearAction();view=nil;clearView();renderDirty=true
   feedback=warn('TIMEOUT')
   ExposedMembers.SPC_UnitPanelStatus=feedback
  end
 end
 if viewToken and clock-viewRequestedAt>2 then clearView();view=nil;renderDirty=true end
end
pump=function()
 if stopped or pumping then return end
 local shared=ExposedMembers.SPC_P0;local r=ExposedMembers.SPC_RuntimeUIRevision or 0
 if backend~=shared or backendVersion~=(shared and shared.Version)then backend=shared;backendVersion=shared and shared.Version;clearAction();view=nil;clearView();unitKey=nil;dirty=true end
 if revision~=r then revision=r;dirty=true end
 local parent=shared and shared.PlayerActionReplies;local port=parent and parent.Views
 if viewPort~=port then viewPort=port;view=nil;clearView();dirty=true end
 local action=actionReady()
 local received=viewReady()
 if not(dirty or renderDirty or action or received)then return end
 pumping=true;renderDirty=false;local observedCause=causeVersion
 local ok=pcall(refresh)
 pumping=false
 if not ok then dirty=causeVersion~=observedCause;renderDirty=false;renderKey=nil;ExposedMembers.SPC_UnitPanelStatus='UNIT_PANEL_CALLBACK_FAILED'end
end
local function mark(pid)
 if type(pid)~='number'or pid==Game.GetLocalPlayer()then signal()end
end
local function selectedChanged(pid,id)
 view=nil;clearView();signal();pump()
end
local function unitChanged(pid,id)
 if type(pid)=='number'and pid~=Game.GetLocalPlayer()then return end
 if unitKey and type(pid)=='number'and type(id)=='number'and unitKey:sub(1,#(pid..':'..id..':'))~=pid..':'..id..':'then return end
 view=nil;clearView();signal();pump()
end
local function bind(name,fn)
 local e=P.Field(Events,name);if e and e.Add then e.Add(fn);hooks[#hooks+1]={e,fn}end
end
ContextPtr:SetInitHandler(function()
 stopped=false;ContextPtr:SetHide(false)
 Controls.ActionWarningClose:RegisterCallback(Mouse.eLClick,dismiss)
 for _,name in ipairs({'CityProductionChanged','CityProductionUpdated','CityProductionCompleted','CityBuildQueueChanged',
  'DistrictBuildProgressChanged','DistrictRemovedFromMap','PlayerTurnActivated'})do bind(name,mark)end
 local capacity=P.Field(LuaEvents,'SPC_ManagementCapacityChanged');if capacity and capacity.Add then capacity.Add(mark);hooks[#hooks+1]={capacity,mark}end
 -- Building map events begin with coordinates, not an owner ID.
 for _,name in ipairs({'BuildingAddedToMap','BuildingRemovedFromMap','CityTransfered','LocalPlayerTurnBegin'})do bind(name,function()signal()end)end
 for _,name in ipairs({'UnitMoveComplete','UnitRemovedFromMap'})do bind(name,unitChanged)end
 -- Optional teleport signature is not narrowed; use the conservative UI cause.
 bind('UnitTeleported',function()selectedChanged()end)
 bind('UnitSelectionChanged',selectedChanged)
 bind('InterfaceModeChanged',function()signal();pump()end)
 bind('LocalPlayerChanged',function()dismiss();clearAction();backend=nil;signal();pump()end)
 bind('LoadScreenClose',function()dismiss();clearAction();backend=nil;signal();pump()end)
 bind('GameCoreEventPublishComplete',pump);bind('GameCoreEventPlaybackComplete',pump)
 Controls.PrepareButton:RegisterCallback(Mouse.eLClick,function()dispatch(false)end)
 Controls.ConfirmButton:RegisterCallback(Mouse.eLClick,function()dispatch(true)end)
 ContextPtr:SetUpdate(tick);pump()
end)
ContextPtr:SetShutdown(function()
 stopped=true;dismiss();clearAction();view=nil;clearView();ContextPtr:ClearUpdate();Controls.ActionGroup:SetHide(true)
 for _,h in ipairs(hooks)do h[1].Remove(h[2])end
end)
