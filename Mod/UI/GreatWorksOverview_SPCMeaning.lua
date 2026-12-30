-- Loaded by the GreatWorksOverview_ extension point (base game and Viewer).
-- Install at Initialize, after expansion and other tooltip overrides. Never
-- replace the host screen, its placement handlers or its calculation of yields.
include('RuntimeCore')
if not SPCP0.MeaningByWork then return end
include('NetworkInput')
local version=SPCP0.VERSION
local lookup=Locale.Lookup
local icons={'Food','Production','Gold','Science','Culture','Faith'}

local function projection()
 local s=ExposedMembers.SPC_P0
 if not s or s.Version~=version or not s.CultureMeaning or not s.GreatWorkFacts then return end
 return s.CultureMeaning.gallery,s.GreatWorkFacts
end

local function receipt(city,building)
 local gallery,facts=projection()
 if not gallery or not facts.acceptedSeq or city:GetOwner()~=Game.GetLocalPlayer()then return end
 local cid=city:GetID()
 if facts.dirtyScope.all or facts.dirtyScope.cities[cid]then return end
 local p=gallery.cities[city:GetOwner()..':'..cid]
 if not p or p.epoch~=facts.epoch or p.reference~=SPCNetworkInput.Reference(city)then return end
 local host=p.hosts[building.Index]
 if host then return {plan=p,host=host,domains=gallery.domains,tips={},rows={}}end
end

local function sources(r,y)
 local names={}
 for _,domain in ipairs(r.domains)do
  local key=domain[1]
  if domain[2]==y and r.plan.domains[key].each>0 then
   names[#names+1]=lookup(GameInfo.Districts[key].Name)
  end
 end
 if #names==2 then return lookup('LOC_SPC_MEANING_JOIN',names[1],names[2])end
 return names[1]
end

local function decorate(r,card,city,add)
 -- The native gallery can repaint a move before the collection is accepted.
 -- Only attribute a building total when ALL its credited slots still match.
 local host=r.host
 for id,w in pairs(host.works)do
  local slot=card.SlotCache[w.slot+1]
  if not slot or slot.DataField_GreatWorkIndex~=id or not r.tips[id]
   or GameInfo.GreatWorks[slot.DataField_GreatWorkType].GreatWorkType~=w.type then return end
 end
 local lines={lookup('LOC_SPC_MEANING_WORK',lookup(city:GetName()))}
 for _,icon in ipairs(icons)do
  local y=string.upper(icon)
  local extra=host.total[y]
  if extra>0 then
   local name=lookup(GameInfo.Yields['YIELD_'..y].Name)
   local large='[ICON_'..icon..'Large]'
   lines[#lines+1]=lookup('LOC_SPC_MEANING_SOURCE',host.each[y],'[ICON_'..icon..']',name,sources(r,y))
   local original=r.rows[large]
   local row=original and original.row or card.ThemeBonusIM:GetInstance()
   -- The original amount has already reached the private national accumulator.
   -- Pass only the delta through AddYield, then combine the visible label.
   add(row,name,large,extra)
   local combined=extra
   if original then combined=original.amount+extra;row.Resource:SetText(large..combined)end
   r.rows[large]={row=row,amount=combined}
   row.Resource:SetToolTipString(lookup('LOC_SPC_MEANING_SUBTOTAL',name,extra))
  end
 end
 if #lines==1 then return end
 if host.bonus>0 then lines[#lines+1]=lookup('LOC_SPC_MEANING_THEME',host.bonus)end
 local suffix='[NEWLINE][NEWLINE]'..table.concat(lines,'[NEWLINE]')
 for id,w in pairs(host.works)do
  card.SlotCache[w.slot+1].EmptySlot:SetToolTipString(r.tips[id]..suffix)
 end
 card.ThemeBonuses:CalculateSize()
 -- Six yields plus Tourism share a single native row. Only use the small
 -- icons when the measured labels would cross the edges of the card.
 if card.ThemeBonuses:GetSizeX()>card.DefaultBG:GetSizeX()-8 then
  for icon,item in pairs(r.rows)do
   item.row.Resource:SetText(icon:gsub('Large%]$',']')..item.amount)
  end
  card.ThemeBonuses:CalculateSize()
 end
 card.ThemeBonuses:ReprocessAnchoring()
end

local initialize=Initialize
function Initialize()
 if not HasCapability('CAPABILITY_GREAT_WORKS_VIEW')then return initialize()end
 local tip,add,populate=GetGreatWorkTooltip,AddYield,PopulateGreatWorkSlot
 local current
 function GetGreatWorkTooltip(buildings,id,kind,building)
  local text=tip(buildings,id,kind,building)
  if current then current.tips[id]=text end
  return text
 end
 function AddYield(row,name,icon,amount)
  if current then current.rows[icon]={row=row,amount=amount}end
  return add(row,name,icon,amount)
 end
 function PopulateGreatWorkSlot(card,city,buildings,building)
  local r=receipt(city,building)
  if not r then return populate(card,city,buildings,building)end
  current=r
  local ok,count=pcall(populate,card,city,buildings,building)
  current=nil
  if not ok then error(count,0)end
  if count then decorate(r,card,city,add)end
  return count
 end

 -- An already-open gallery may have rendered while a move was unconfirmed.
 -- Follow publication and confirmed changes only. Never poll the slot API.
 local update,clear,shutdown=UpdateGreatWorks,ClearGreatWorkTransfer,OnShutdown
 local seen
 local function stamp()
  local gallery,g=projection()
  if not gallery or not next(gallery.cities)then return end
  local dirty=not g.acceptedSeq or g.dirtyScope.all or next(g.dirtyScope.cities)~=nil
  return g.epoch..':'..g.inputRevision..':'..tostring(dirty)..':'..gallery.revision
 end
 function UpdateGreatWorks()
  seen=stamp()
  return update()
 end
 local function published()
  if not ContextPtr:IsHidden() and Controls.PlacingContainer:IsHidden() and seen~=stamp()then UpdateGreatWorks()end
 end
 function ClearGreatWorkTransfer()
  clear()
  published()
 end
 function OnShutdown()
  Events.GameCoreEventPublishComplete.Remove(published)
  Events.GameCoreEventPlaybackComplete.Remove(published)
  return shutdown()
 end
 Events.GameCoreEventPublishComplete.Add(published)
 Events.GameCoreEventPlaybackComplete.Add(published)
 return initialize()
end
