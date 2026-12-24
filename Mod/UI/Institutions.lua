-- Fixed institution category at the top of city details. UI-only, no requests or polling.
include('InstanceManager')
include('InstitutionPresentation')
local M=SPCInstitutionPresentation
local parent,last
local rows=InstanceManager:new('InstitutionRowInstance','Top',Controls.InstitutionRows)
local networks=InstanceManager:new('InstitutionRowInstance','Top',Controls.NetworkRows) -- D0075 network section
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
 Controls.InstitutionRows:CalculateSize();Controls.NetworkRows:CalculateSize();Controls.InstitutionContainer:CalculateSize()
 if parent then
  parent:CalculateSize();parent:ReprocessAnchoring()
  local stack=ContextPtr:LookUpControl('/InGame/CityPanelOverview/PanelStack')
  if stack then stack:CalculateSize();stack:ReprocessAnchoring() end
 end
end
local function render(data,v)
 if not parent then
  parent=ContextPtr:LookUpControl('/InGame/CityPanelOverview/BreakdownStack')
  if not parent then return end
  Controls.InstitutionContainer:ChangeParent(parent)
 end
 top()
 if not v then Controls.InstitutionContainer:SetHide(true);rows:ResetInstances();networks:ResetInstances();last=nil;size();return end
 local signature=tostring(v.owner)..':'..v.cityID..':'..M.Signature(v)
 if signature==last then return end;last=signature
 Controls.InstitutionContainer:SetHide(false)
 Controls.InstitutionHeader:SetText(Locale.Lookup('LOC_SPC_INSTITUTIONS_HEADER'))
 rows:ResetInstances()
 local known=type(v.active)=='number' and v.activeStatus~='UNKNOWN'
 local highest=0
 for _,entry in ipairs(M.GetRows(v)) do
  if not entry.historical and entry.level<=v.potential and known and entry.level<=v.active then highest=math.max(highest,entry.level) end
 end
 for index,entry in ipairs(M.GetRows(v)) do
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
 networks:ResetInstances()
 local list=M.NetworkRows(v)
 Controls.NetworkHeaderGrid:SetHide(#list==0 and not (v.network and v.network.enabled))
 Controls.NetworkHeader:SetText(M.NetworkHeader(v))
 for _,entry in ipairs(list)do
  local row=networks:GetInstance()
  row.Icon:SetIcon(M.NetworkIcon(entry),32);row.Icon:SetSizeVal(32,32)
  row.Name:SetText(M.NetworkName(entry));row.State:SetText(M.NetworkState(entry))
  row.Name:SetColorByName('White');row.State:SetColorByName('White')
  row.Name:SetAlpha(.9);row.Icon:SetAlpha(1);row.State:SetAlpha(entry.pending and 1 or .8)
  row.Top:SetToolTipString(M.NetworkTooltip(entry,v))
 end
 size()
end
ContextPtr:SetInitHandler(function() ContextPtr:SetHide(false);Controls.InstitutionContainer:SetHide(true);LuaEvents.SPC_InstitutionOverview.Add(render) end)
ContextPtr:SetShutdown(function() LuaEvents.SPC_InstitutionOverview.Remove(render);last=nil;rows:DestroyInstances();networks:DestroyInstances();if parent then parent:DestroyChild(Controls.InstitutionContainer);parent=nil end end)
