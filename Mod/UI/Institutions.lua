-- Event-driven city details. Only the explicit checkbox can send an action.
include('InstanceManager')
include('RuntimeCore')
include('InstitutionPresentation')
include('NetworkReceptionUI')
local M,Reception=SPCInstitutionPresentation,SPCNetworkReceptionUI
local parent,last,action
local rows=InstanceManager:new('InstitutionRowInstance','Top',Controls.InstitutionRows)
local networks=InstanceManager:new('NetworkKindInstance','Top',Controls.NetworkRows)
local notes=InstanceManager:new('NetworkNoteInstance','Top',Controls.NetworkNotes)
local function top()
 local children=parent:GetChildren()
 local own=tostring(Controls.InstitutionContainer)
 if children[1] and tostring(children[1])==own then return end
 local ranks={}
 for i,c in ipairs(children) do ranks[tostring(c)]=i end
 ranks[own]=0
 -- Native SortChildren passes controls; preserve every other direct sibling's order.
 parent:SortChildren(function(a,b)return ranks[tostring(a)]<ranks[tostring(b)] end)
end
local function size()
 Controls.InstitutionRows:CalculateSize();Controls.NetworkRows:CalculateSize();Controls.NetworkNotes:CalculateSize()
 Controls.NetworkSection:CalculateSize();Controls.InstitutionContainer:CalculateSize()
 if parent then
  parent:CalculateSize();parent:ReprocessAnchoring()
  local stack=ContextPtr:LookUpControl('/InGame/CityPanelOverview/PanelStack')
  if stack then stack:CalculateSize();stack:ReprocessAnchoring() end
  local scroll=ContextPtr:LookUpControl('/InGame/CityPanelOverview/PanelScrollPanel')
  if scroll then scroll:CalculateInternalSize()end
 end
end
local function networkRow(v,entry)
 local row=networks:GetInstance()
 if not row.lines then
  row.lines=InstanceManager:new('NetworkSourceInstance','Top',row.Sources)
  function row:OnResetting()self.lines:ResetInstances()end
  function row:OnDestroying()self.lines:DestroyInstances()end
 end
 row.Emblem:SetIcon(M.NetworkIcon(entry),32);row.Emblem:SetSizeVal(32,32)
 row.Kind:SetText(M.NetworkName(entry));row.Cost:SetText(M.NetworkCost(v.network,entry))
 row.Cost:SetColorByName(entry.paid and 'StatBadCS' or 'White')
 -- Center each pair on its taller label. Match the 8-unit insets and 4-unit source gap.
 local hasSources=#entry.members>0
 local titleHeight=math.max(hasSources and 21 or 26,row.Kind:GetSizeY(),row.Cost:GetSizeY())
 row.TitleLine:SetSizeY(titleHeight)
 local y=8+titleHeight+(hasSources and 4 or 0)
 row.Sources:SetOffsetY(y)
 for _,source in ipairs(entry.members)do
  local line=row.lines:GetInstance()
  local name,level=M.NetworkMember(v,source)
  line.City:SetText(name);line.Level:SetText(level)
  line.Top:SetSizeY(math.max(21,line.City:GetSizeY(),line.Level:GetSizeY()))
 end
 row.Sources:CalculateSize();row.Sources:ReprocessAnchoring()
 row.Top:SetSizeY(y+row.Sources:GetSizeY()+8)
 row.Top:SetToolTipString(M.NetworkTooltip(entry,v))
end
local function networkNote(note)
 local row=notes:GetInstance()
 row.Heading:SetHide(not note.head);row.Body:SetHide(not note.head);row.Empty:SetHide(note.head~=nil)
 if note.head then
  row.Heading:SetText(note.head);row.Body:SetText(note.body)
  row.Top:SetSizeY(math.max(34,16+row.Heading:GetSizeY(),16+row.Body:GetSizeY()))
 else
  row.Empty:SetText(note.body);row.Top:SetSizeY(math.max(34,16+row.Empty:GetSizeY()))
 end
 row.Top:SetToolTipString(note.tip)
end
local function renderNetwork(data,v)
 networks:ResetInstances();notes:ResetInstances()
 local b=v.network;Controls.NetworkSection:SetHide(b==nil)
 if not b then return end
 Controls.NetworkHeader:SetText(M.NetworkHeader())
 local state,total=M.NetworkSummary(b)
 local item=b.token and Reception.Action(data.City,b,b.epoch,b.turn)
 local switch=Controls.NetworkSwitch
 switch:SetCheck(b.enabled==true);switch:GetTextButton():SetText(state)
 local tip=item and Locale.Lookup(item.Name)..'[NEWLINE][NEWLINE]'..item.ToolTip or Locale.Lookup('LOC_SPC_NETWORK_UNCONFIRMED')
 switch:SetToolTipString(tip);Controls.NetworkSummary:SetToolTipString(tip)
 Controls.NetworkTotal:SetText(total)
 Controls.NetworkTotal:SetColorByName(b.cost and b.cost>0 and 'StatBadCS' or 'White')
 for _,entry in ipairs(b.rows)do if entry.kind~='HUB' then networkRow(v,entry)end end
 for _,note in ipairs(M.NetworkNotes(v))do networkNote(note)end
 return item
end
local function toggle()
 local item=action
 if not item then return end
 -- The native check animates on click. Restore the displayed value until
 -- the same authoritative publication that updates the project arrives.
 Controls.NetworkSwitch:SetCheck(item.ExpectedEnabled)
 Reception.SubmitSelected(SPCP0,item)
end
local function render(data,v)
 if not parent then
  parent=ContextPtr:LookUpControl('/InGame/CityPanelOverview/BreakdownStack')
  if not parent then return end
  Controls.InstitutionContainer:ChangeParent(parent)
 end
 local signature=v and table.concat({v.owner,v.cityID,v.x,v.y,M.Signature(v)},':')
 if v and signature==last then top();return end
 -- A partial redraw represents neither view. Publish the action only after layout.
 last,action=nil,nil
 Controls.NetworkSwitch:SetDisabled(true)
 top()
 if not v then
  Controls.InstitutionContainer:SetHide(true)
  rows:ResetInstances();networks:ResetInstances();notes:ResetInstances();size();return
 end
 Controls.InstitutionContainer:SetHide(false)
 local institutions=M.GetRows(v)
 Controls.InstitutionHeaderGrid:SetHide(#institutions==0)
 Controls.InstitutionHeader:SetText(Locale.Lookup('LOC_SPC_INSTITUTIONS_HEADER'))
 rows:ResetInstances()
 local known=type(v.active)=='number' and v.activeStatus~='UNKNOWN'
 local highest=0
 for _,entry in ipairs(institutions) do
  if not entry.historical and entry.level<=v.potential and known and entry.level<=v.active then highest=math.max(highest,entry.level) end
 end
 for index,entry in ipairs(institutions) do
  local row=rows:GetInstance()
  local enabled=entry.established and not entry.historical and known and entry.level<=v.active
  local current=enabled and entry.level==highest
  local state=entry.historical and 'LEGACY' or not entry.established and 'PREVIEW' or not known and 'UNKNOWN' or (not enabled and 'INACTIVE' or (current and 'CURRENT' or 'ENABLED'))
  row.Icon:SetIcon('ICON_SPC_LEVEL_'..entry.kind..'_'..entry.level,32)
  row.Icon:SetSizeVal(32,32) -- Match atlas cell and control size; resizing alone does not resample the icon.
  row.Name:SetText(M.Label(entry,'name'))
  row.State:SetText(Locale.Lookup('LOC_SPC_INSTITUTION_'..state))
  row.Name:SetColorByName(current and 'Gold' or 'White')
  row.State:SetColorByName(current and 'Gold' or 'White')
  row.Name:SetAlpha(not entry.established and .65 or current and 1 or .9)
  row.Icon:SetAlpha(1) -- Keep the original district palette; text/status carry stage emphasis.
  row.State:SetAlpha(state=='ENABLED' and .65 or state=='PREVIEW' and .7 or 1)
  row.Top:SetToolTipString(M.Tooltip(index,v))
 end
 local item=renderNetwork(data,v)
 size()
 if item then Controls.NetworkSwitch:SetDisabled(false)end
 last,action=signature,item
end
ContextPtr:SetInitHandler(function()
 ContextPtr:SetHide(false);Controls.InstitutionContainer:SetHide(true)
 Controls.NetworkSwitch:RegisterCheckHandler(toggle)
 LuaEvents.SPC_InstitutionOverview.Add(render)
end)
ContextPtr:SetShutdown(function()
 LuaEvents.SPC_InstitutionOverview.Remove(render);last=nil;action=nil
 rows:DestroyInstances();networks:DestroyInstances();notes:DestroyInstances()
 if parent then parent:DestroyChild(Controls.InstitutionContainer);parent=nil end
end)
