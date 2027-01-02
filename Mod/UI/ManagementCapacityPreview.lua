-- B566 specialization capacity window (D0067). Drafts stay in this UI context, like
-- policy cards: nothing takes effect until Confirm. Gameplay applies the whole draft
-- or none of it and replies with a fresh view; close and Undo discard the draft.
include("RuntimeCore")
include("SafeCallbacks")
include("ReadFailure")
local P = SPCP0
local trace
pcall(function()
 include("ExpeditionTrainingDiagnostics")
 trace = SPCSafeCallbacks.OpenTrace(SPCExpeditionTrainingDiagnostics, P, "CAPACITY_UI")
end)
local function note(stage, data) if trace then pcall(trace, stage, data) end end
local function code(text) return type(text) == "string" and text:match("([A-Z][A-Z0-9_]+)%s*$") or nil end
local perCity = 4
local view           -- current opening only: total, used and one row per owned city
local samples = {}   -- per row: cityID, name, profession, potential, arrived, assigned, draft
local rows = {}
local pending        -- outstanding request {token, action}
local waitingForTurn = false
local notice         -- one short player-facing message, or nil for the default note
local hudRevision
local topStack, launchStack
local launchPath = "/InGame/LaunchBar/"
local topPath = "/InGame/TopPanel/"
local professions = {RESEARCH=true, CULTURE=true, INDUSTRY=true, COMMERCE=true}

local function sum(field)
  local used = 0
  for _, sample in ipairs(samples) do used = used + sample[field] end
  return used
end

local emblems = {
  RESEARCH="ICON_DISTRICT_CAMPUS", CULTURE="ICON_DISTRICT_THEATER",
  COMMERCE="ICON_DISTRICT_COMMERCIAL_HUB", INDUSTRY="ICON_DISTRICT_INDUSTRIAL_ZONE",
}
-- Promotion button visual states. Natively 0, 4 and 5 all read as gold and only 3 is dark,
-- so gold is kept for active levels and everything else is dark with text explaining why.
local VIS_DARK, VIS_EARNED = 3, 4
local ABILITY_COLOR = {ACTIVE="[COLOR:ResGoldLabelCS]", INACTIVE="", UNBUILT=""}

-- Ability names are the headings inside each institution's help text ("Name:" then a line break),
-- so the window reuses the one localized source instead of keeping a second name list.
local function abilityNames(help)
  local names = {}
  for heading in help:gmatch("%[NEWLINE%]%[NEWLINE%]([^%[]-)%s*%[NEWLINE%]") do
    local name = heading:match("^(.-)：$") or heading:match("^(.-):$")
    if name and name ~= "" then names[#names+1] = name end
  end
  return names
end

-- Potential is shown to the player as "institution established"; arrived capacity as "active".
-- Returns the slot visual, ability state, title note and whether the slot is furthest from active.
local function levelState(sample, level)
  local built = level <= sample.potential
  local arrived = level <= sample.arrived
  local allocated = level <= sample.draft
  local active = built and arrived
  local note = ""
  if arrived and not allocated then
    note = Locale.Lookup("LOC_SPC_CAP_WITHDRAW")
  elseif allocated and not arrived then
    note = Locale.Lookup("LOC_SPC_CAP_ARRIVES", level - sample.arrived)
  elseif arrived and not built then
    note = Locale.Lookup("LOC_SPC_CAP_ARRIVED")
  end
  local state = (active and "ACTIVE") or (built and "INACTIVE") or "UNBUILT"
  return active and VIS_EARNED or VIS_DARK, state, note, not built and not allocated and not arrived
end

local function status(sample)
  if sample.draft ~= sample.assigned then return Locale.Lookup("LOC_SPC_CAP_STATUS_UNCONFIRMED") end
  if sample.assigned == 0 then return Locale.Lookup("LOC_SPC_CAP_STATUS_IDLE") end
  if sample.arrived < sample.assigned then return Locale.Lookup("LOC_SPC_CAP_STATUS_GROWING") end
  return Locale.Lookup("LOC_SPC_CAP_STATUS_SETTLED")
end

local function refreshHud()
  local data = ExposedMembers.SPC_P0
  local summary = data and data.CapacitySummary
  if not summary or summary.owner ~= Game.GetLocalPlayer() then
    if hudRevision == false then return end
    Controls.HUDCount:SetText("-")
    Controls.Readout:SetToolTipString(Locale.Lookup("LOC_SPC_CAP_TITLE"))
    note("CAPACITY_HUD", {point = summary and "OTHER_OWNER" or "NO_SUMMARY"})
    hudRevision = false
    return
  end
  if summary.revision == hudRevision then return end
  hudRevision = summary.revision
  -- Match Trade Routes. Only the allocated number changes color.
  local used = tostring(summary.used)
  if summary.used < summary.total then
    used = "[COLOR_GREEN]" .. used .. "[ENDCOLOR]"
  elseif summary.used > summary.total then
    used = "[COLOR_RED]" .. used .. "[ENDCOLOR]"
  end
  Controls.HUDCount:SetText(used .. "/" .. tostring(summary.total))
  Controls.Readout:SetToolTipString(Locale.Lookup("LOC_SPC_CAP_HUD", summary.used, summary.total))
  note("CAPACITY_HUD", {point = "SHOWN", owner = summary.owner, capacityRevision = summary.revision,
    capacityUsed = summary.used, capacityTotal = summary.total})
end

local function render()
  local free = view and (view.total - sum("draft"))
  local dirty = false
  for i, sample in ipairs(samples) do
    local row = rows[i]
    if sample.profession then
      for level, slot in ipairs(row.slots) do
        local visual, state, arrival, remote = levelState(sample, level)
        slot.Slot:SetDisabled(true)
        slot.Slot:SetVisState(visual)
        slot.Fade:SetHide(not remote)
        slot.Header:SetOffsetY(visual == VIS_EARNED and 4 or 3)
        slot.InstitutionIcon:SetAlpha(state == "UNBUILT" and 0.45 or 1)
        slot.Arrival:SetText(arrival)
        -- Leave the right side of the title for the arrival note.
        local room = row.slotWidth - 52
        if arrival ~= "" then room = room - slot.Arrival:GetSizeX() - 8 end
        slot.InstitutionName:SetTruncateWidth(room)
        slot.InstitutionName:SetText(slot.name)
        local text = ABILITY_COLOR[state] .. Locale.Lookup("LOC_SPC_CAP_ABILITY_" .. state)
        if ABILITY_COLOR[state] ~= "" then text = text .. "[ENDCOLOR]" end
        for _, ability in ipairs(slot.abilities) do ability.AbilityState:SetText(text) end
      end
      row.Levels:SetText(Locale.Lookup("LOC_SPC_CAP_CITY_LEVELS", sample.potential,
        math.min(sample.potential, sample.arrived)))
    else
      row.Levels:SetText("")
    end
    row.Status:SetText(status(sample))
    row.Points:SetText(tostring(sample.draft) .. " / " .. tostring(perCity))
    row.Minus:SetDisabled(pending ~= nil or sample.draft == 0)
    row.Plus:SetDisabled(pending ~= nil or sample.draft >= perCity or free <= 0)
    if sample.draft ~= sample.assigned then dirty = true end
  end
  Controls.Available:SetText(view and Locale.Lookup("LOC_SPC_CAP_FREE", free) or "")
  Controls.Total:SetText(view and Locale.Lookup("LOC_SPC_CAP_TOTAL", view.total) or "")
  Controls.Notice:SetText(notice or Locale.Lookup("LOC_SPC_CAP_PREVIEW_NOTE"))
  Controls.Confirm:SetDisabled(pending ~= nil or not dirty)
  Controls.Undo:SetDisabled(pending ~= nil or not dirty)
end

-- Vanilla slot width is 204 and the card 300 on screens of 1280 or wider; narrower screens
-- shrink both down to the slot texture's 174 minimum so four levels still fit beside the card.
local function layout()
  local width = UIManager:GetScreenSizeVal()
  local wide = width >= 1280
  local gap, card = wide and 28 or 20, wide and 300 or 240
  local slotWidth = math.max(174, math.min(204, math.floor((width - 48 - card - 4 * gap) / 4)))
  -- The window hugs the rows instead of spanning the screen.
  local rowWidth = card + 4 * (gap + slotWidth)
  Controls.Window:SetSizeX(math.min(width, math.max(1024, rowWidth + 64)))
  for _, row in ipairs(rows) do
    row.slotWidth = slotWidth
    row.Root:SetSizeX(rowWidth)
    row.Card:SetSizeX(card)
    for level, slot in ipairs(row.slots) do
      local x = card + level * gap + (level - 1) * slotWidth
      row["Path" .. level]:SetOffsetX(x - gap)
      row["Path" .. level]:SetSizeX(gap)
      slot.Slot:SetOffsetX(x)
      slot.Slot:SetSizeX(slotWidth)
      for _, ability in ipairs(slot.abilities) do
        ability.Line:SetSizeX(slotWidth - 24)
        ability.AbilityName:SetTruncateWidth(slotWidth - 90)
      end
    end
  end
  Controls.Cities:CalculateSize()
  Controls.CityScroll:CalculateSize()
  render()
end

local function adjust(sample, delta)
  local amount = sample.draft + delta
  local total = view and view.total or 0
  if pending or amount < 0 or amount > perCity or (delta > 0 and sum("draft") >= total) then return end
  sample.draft = amount
  render()
end

local function buildRow(sample)
  local row = {slots={}}
  ContextPtr:BuildInstanceForControl("CapacityCityRow", row, Controls.Cities)
  row.Name:SetText(Locale.Lookup(sample.name))
  if sample.profession then
    row.Emblem:SetIcon(emblems[sample.profession], 50)
    row.Title:SetText(Locale.Lookup("LOC_SPC_CAP_CITY_TITLE", Locale.Lookup("LOC_SPC_LEVEL_" .. sample.profession)))
    for level = 1, perCity do
      local slot = {abilities={}}
      ContextPtr:BuildInstanceForControl("CapacityLevelSlot", slot, row.Slots)
      local key = "LOC_SPC_" .. sample.profession .. "_INSTITUTION_" .. level
      local help = Locale.Lookup(key .. "_HELP")
      slot.InstitutionIcon:SetIcon("ICON_SPC_LEVEL_" .. sample.profession .. "_" .. level, 24)
      slot.name = Locale.Lookup(key)
      -- Only city details can fill the progress and manuscript slots.
      local description = help:gsub("@SPC_METRIC@", ""):gsub("@SPC_METRIC_INSIGHT@", "")
      slot.Slot:SetToolTipString(slot.name .. "[NEWLINE][NEWLINE]" .. description)
      for _, name in ipairs(abilityNames(help)) do
        local ability = {}
        ContextPtr:BuildInstanceForControl("CapacityAbility", ability, slot.Abilities)
        ability.AbilityName:SetText(name)
        slot.abilities[#slot.abilities+1] = ability
      end
      row.slots[level] = slot
    end
  else
    -- Capacity can be allocated before the city has a specialization; it has no levels to show yet.
    row.Emblem:SetIcon("ICON_DISTRICT_CITY_CENTER", 50)
    -- An unreadable fact is not "no specialization".
    row.Title:SetText(Locale.Lookup(sample.unknown and "LOC_SPC_CAP_CITY_FACTS_UNKNOWN" or "LOC_SPC_CAP_CITY_UNSPECIALIZED"))
    for level = 1, perCity do row["Path" .. level]:SetHide(true) end
  end
  row.Minus:RegisterCallback(Mouse.eLClick, function() adjust(sample, -1) end)
  row.Plus:RegisterCallback(Mouse.eLClick, function() adjust(sample, 1) end)
  return row
end

local function clearView()
  if not view then return end
  view, samples, rows = nil, {}, {}
  Controls.Cities:DestroyAllChildren()
end

-- A fresh Gameplay view replaces every row and discards any draft.
local function apply(value)
  clearView()
  view = value
  for _, city in ipairs(value.cities) do
    local sample = {cityID=city.cityID, name=city.name, potential=city.potential or 0,
      arrived=city.effective, assigned=city.allocated, draft=city.allocated,
      profession=professions[city.specialization] and city.specialization or nil,
      unknown=city.specialization == "UNKNOWN"}
    samples[#samples+1] = sample
    rows[#rows+1] = buildRow(sample)
  end
  layout()
end

local function reason(text)
  text = tostring(text or "")
  if text:find("CAPACITY_POOL_EXCEEDED", 1, true) then return Locale.Lookup("LOC_SPC_CAP_REASON_POOL") end
  if text:find("CAPACITY_CITY_NOT_OWNED", 1, true) then return Locale.Lookup("LOC_SPC_CAP_REASON_CITY") end
  return Locale.Lookup("LOC_SPC_CAP_REASON_OTHER", text:match("[A-Z][A-Z_]+[A-Z]") or "UNKNOWN")
end

local function receive()
  if not pending then return true end
  local data = ExposedMembers.SPC_P0
  local reply = data and data.CapacityReply
  if not reply or reply.token ~= pending.token then return false end
  local action = pending.action
  pending = nil
  notice = nil
  note("CAPACITY_UI_REPLY", {requestAction = action, requestResult = reply.ok, reason = code(reply.reason),
    viewResult = reply.view ~= nil, viewReason = code(reply.viewReason),
    capacityTotal = reply.view and reply.view.total, capacityUsed = reply.view and reply.view.used,
    cityCount = reply.view and #reply.view.cities})
  if reply.view and UIManager:IsInPopupQueue(ContextPtr) then apply(reply.view) end
  if not reply.ok then
    notice = Locale.Lookup(action == "CAPACITY_SET" and "LOC_SPC_CAP_FAILED" or "LOC_SPC_CAP_READ_FAILED", reason(reply.reason))
  else
    if action == "CAPACITY_SET" then LuaEvents.SPC_ManagementCapacityChanged() end
    -- An applied allocation whose fresh view failed: say so, never "not applied".
    if not reply.view then notice = Locale.Lookup("LOC_SPC_CAP_APPLIED_VIEW_FAILED", reason(reply.viewReason)) end
  end
  render()
  refreshHud()
  return true
end

-- Delivery is unconfirmed after either boundary. Never infer a failed allocation or resend.
local lastFailure
local function unconfirmed(pid, action, token, phase, err)
  local f = err and SPCReadFailure.Classify(err, phase) or {phase=phase}
  f.owner, f.action, f.token, f.outcome = pid, action, token, "UNCONFIRMED"
  f.reason = (code(err) or phase):sub(1, 100)
  lastFailure = f
  ExposedMembers.SPC_CapacityUIFailure = f
end

local function send(action, allocations)
  local pid = Game.GetLocalPlayer()
  ExposedMembers.SPC_P0_UISequence = (ExposedMembers.SPC_P0_UISequence or 0) + 1
  local token = P.VERSION .. ":CAP:" .. tostring(Game.GetCurrentGameTurn()) .. ":" .. tostring(ExposedMembers.SPC_P0_UISequence)
  pending = {token=token, action=action}
  notice = Locale.Lookup(action == "CAPACITY_SET" and "LOC_SPC_CAP_SUBMITTING" or "LOC_SPC_CAP_LOADING")
  local ok, err = pcall(UI.RequestPlayerOperation, pid, PlayerOperations.EXECUTE_SCRIPT,
    {OnStart="SPC_P0_Request", Action=action, Token=token, Allocations=allocations})
  if not ok then unconfirmed(pid, action, token, "CAPACITY_UI_SEND_FAILED", err) end
  if trace then
    local count = 0
    for _ in (allocations or ""):gmatch("[^;]+") do count = count + 1 end
    note("CAPACITY_UI_SEND", {owner = pid, requestAction = action, requestAccepted = ok, cityCount = count})
  end
  if not ok then
    pending = nil
    notice = Locale.Lookup("LOC_SPC_CAP_NO_RESPONSE")
    render()
    return
  end
  render()
  local elapsed = 0
  ContextPtr:SetUpdate(function(dt)
    elapsed = elapsed + dt
    if receive() then ContextPtr:ClearUpdate()
    elseif elapsed >= 10 then
      ContextPtr:ClearUpdate()
      unconfirmed(pid, action, token, "CAPACITY_UI_TIMEOUT")
      note("CAPACITY_UI_REPLY", {requestAction = action, point = "TIMEOUT"})
      pending = nil
      notice = Locale.Lookup("LOC_SPC_CAP_NO_RESPONSE")
      render()
    end
  end)
end

local function discard()
  for _, sample in ipairs(samples) do sample.draft = sample.assigned end
  render()
end

local function confirm()
  local parts = {}
  for _, sample in ipairs(samples) do
    if sample.draft ~= sample.assigned then parts[#parts+1] = tostring(sample.cityID) .. ":" .. tostring(sample.draft) end
  end
  if pending or #parts == 0 then return end
  send("CAPACITY_SET", table.concat(parts, ";"))
end

local function closePanel()
  if UIManager:IsInPopupQueue(ContextPtr) then
    UIManager:DequeuePopup(ContextPtr)
  end
  Controls.Backdrop:SetHide(true)
  Controls.Window:SetHide(true)
  waitingForTurn = false
  -- A read belongs to this opening. A submitted allocation still needs its reply.
  if pending and pending.action == "CAPACITY_READ" then
    ContextPtr:ClearUpdate()
    pending = nil
  end
  clearView()
end

-- The owner turn and Gameplay's capacity tick can arrive in either order.
-- Only an opening without a view waits. Publications never refresh a draft.
local function readWhenReady()
  if not waitingForTurn then return end
  local pid = Game.GetLocalPlayer()
  local data = ExposedMembers.SPC_P0
  local summary = data and data.CapacitySummary
  if not summary or summary.owner ~= pid or summary.completedTurn ~= Game.GetCurrentGameTurn()
      or not Players[pid]:IsTurnActive() then return end
  waitingForTurn = false
  send("CAPACITY_READ")
end

local function onPublish()
  refreshHud()
  readWhenReady()
end

local function openPanel()
  local screens = ContextPtr:LookUpControl("/InGame/Screens")
  if not screens then return end
  ContextPtr:ChangeParent(screens)
  ContextPtr:SetHide(false)
  Controls.Backdrop:SetHide(false)
  Controls.Window:SetHide(false)
  layout()
  UIManager:QueuePopup(ContextPtr, PopupPriority.Low, {
    RenderAtCurrentParent=true,
    InputAtCurrentParent=true,
    AlwaysVisibleInQueue=true,
  })
  Controls.ScreenAnimIn:SetToBeginning()
  Controls.ScreenAnimIn:Play()
  if pending then return end
  waitingForTurn = true
  readWhenReady()
  if waitingForTurn then
    notice = Locale.Lookup("LOC_SPC_CAP_WAIT_TURN")
    render()
  end
end

local function resizeLaunch(stack)
  stack:CalculateSize()
  local width = stack:GetSizeX()
  local backing = ContextPtr:LookUpControl(launchPath .. "LaunchBacking")
  local tile = ContextPtr:LookUpControl(launchPath .. "LaunchBackingTile")
  if backing then backing:SetSizeX(width + 116) end
  if tile then tile:SetSizeX(width - 20) end
  LuaEvents.LaunchBar_Resize(width)
end

local function resizeTop()
  topStack:CalculateSize()
  local info = ContextPtr:LookUpControl(topPath .. "InfoStack")
  if info then info:CalculateSize() end
end

local function detach()
  if topStack then
    Controls.Readout:ChangeParent(Controls.Parking)
    resizeTop()
    topStack = nil
  end
  if launchStack then
    Controls.LaunchItem:ChangeParent(Controls.Parking)
    resizeLaunch(launchStack)
    launchStack = nil
  end
  closePanel()
end

local function attach()
  if not P.IsTestPlayer(Game.GetLocalPlayer()) then
    detach()
    return
  end
  -- The reparented HUD controls can be visible before the panel context is shown.
  ContextPtr:SetHide(false)
  if not topStack then
    topStack = ContextPtr:LookUpControl(topPath .. "StaticInfoStack")
    if topStack then
      Controls.Readout:ChangeParent(topStack)
      local trade = ContextPtr:LookUpControl(topPath .. "TradeRoutes")
      if trade then
        for index, child in ipairs(topStack:GetChildren()) do
          if child == trade or (trade.CData and child.CData == trade.CData) then
            -- Lua index of TradeRoutes is the zero-based slot immediately after it.
            topStack:AddChildAtIndex(Controls.Readout, index)
            break
          end
        end
      end
      resizeTop()
    end
  end
  if not launchStack then
    launchStack = ContextPtr:LookUpControl(launchPath .. "ButtonStack")
    if launchStack then
      Controls.LaunchItem:ChangeParent(launchStack)
      resizeLaunch(launchStack)
    end
  end
  hudRevision = nil
  refreshHud()
end

Controls.ModalBG:SetTexture("Governors_BackgroundTile_ScreenFill")
Controls.ModalScreenTitle:SetText(Locale.Lookup("LOC_SPC_CAP_TITLE"))
Controls.YieldsContainer:SetHide(true)
Controls.OpenButton:RegisterCallback(Mouse.eLClick, function()
  if UIManager:IsInPopupQueue(ContextPtr) then closePanel() else openPanel() end
end)
ContextPtr:SetInputHandler(function(input)
  if UIManager:IsInPopupQueue(ContextPtr) and input:GetMessageType()==KeyEvents.KeyUp
      and input:GetKey()==Keys.VK_ESCAPE then
    closePanel()
    return true
  end
  return false
end, true)
Controls.ModalScreenClose:RegisterCallback(Mouse.eLClick, closePanel)
Controls.Undo:RegisterCallback(Mouse.eLClick, discard)
Controls.Confirm:RegisterCallback(Mouse.eLClick, confirm)

Events.LoadGameViewStateDone.Add(attach)
Events.LoadScreenClose.Add(attach)
Events.GameCoreEventPublishComplete.Add(onPublish)
Events.LocalPlayerTurnBegin.Add(readWhenReady)
ContextPtr:SetInitHandler(function(isReload) if isReload then attach() end end)
ContextPtr:SetShutdown(function()
  if lastFailure and ExposedMembers.SPC_CapacityUIFailure == lastFailure then ExposedMembers.SPC_CapacityUIFailure = nil end
  Events.LoadGameViewStateDone.Remove(attach)
  Events.LoadScreenClose.Remove(attach)
  Events.GameCoreEventPublishComplete.Remove(onPublish)
  Events.LocalPlayerTurnBegin.Remove(readWhenReady)
  detach()
end)
