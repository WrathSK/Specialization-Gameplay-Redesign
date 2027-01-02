"""B566 capacity window with the real UI Lua: drafts stay local until Confirm,
Gameplay replies through ExposedMembers. B633 pairs the window with the actual
Gameplay capacity handler for the loss and return sequence."""
import sqlite3
import unittest
from contextlib import closing
from pathlib import Path
from xml.etree import ElementTree as ET

from lupa.lua51 import LuaRuntime

MOD = Path(__file__).resolve().parents[1] / "Mod"
PANEL = MOD / "UI" / "ManagementCapacityPreview"
MODEL = """
local function event()
  local e = {}
  e.Add = function(f) assert(not e.fire); e.fire = f end
  e.Remove = function(f) assert(e.fire == f); e.fire = nil end
  return e
end
Events = {LoadGameViewStateDone=event(), LoadScreenClose=event(), GameCoreEventPublishComplete=event(),
          LocalPlayerTurnBegin=event()}
Mouse = {eLClick=1}
KeyEvents={KeyUp=2}; Keys={VK_ESCAPE=27}; PopupPriority={Low=1}
texts = texts or {}
Locale = {Lookup=function(tag, ...) return texts[tag] or (tag .. table.concat({...}, "/")) end}
eligible = true
PlayerConfigurations = {[0]={
  GetCivilizationTypeName=function() return eligible and "CIVILIZATION_SPC_AMERICA" or "OTHER" end,
  GetLeaderTypeName=function() return "LEADER_SPC_T_ROOSEVELT" end}}
activeTurn=true
Players = {[0]={IsHuman=function() return true end, IsTurnActive=function() return activeTurn end}}
GameConfiguration = {IsAnyMultiplayer=function() return false end}
turn = 60
Game = {GetLocalPlayer=function() return 0 end, GetCurrentGameTurn=function() return turn end}
ExposedMembers = {SPC_P0={CapacitySummary={owner=0,revision=1,used=6,total=10,completedTurn=turn}}}
PlayerOperations = {EXECUTE_SCRIPT=7}
packets = {}
UI = {RequestPlayerOperation=function(pid,op,packet) assert(pid==0 and op==7); packets[#packets+1]=packet end}
function city(id,name,kind,potential,effective,allocated)
  return {cityID=id,name="LOC_CITY_NAME_"..name,specialization=kind,potential=potential,effective=effective,allocated=allocated,active=math.min(potential,effective)}
end
function sampleView(detroit)
  return {owner=0,total=10,used=6+(detroit or 0),cities={city(1,"WASHINGTON","RESEARCH",1,2,3),city(2,"BOSTON","CULTURE",3,1,1),
    city(3,"NEW_YORK","COMMERCE",3,2,2),city(4,"DETROIT","INDUSTRY",4,0,detroit or 0),city(5,"SEATTLE","NONE",0,0,0)}}
end
-- Gameplay's reply to the newest packet, then one update tick in the window context.
function reply(ok,view,reason)
  ExposedMembers.SPC_P0.CapacityReply={token=packets[#packets].Token,ok=ok,view=view,reason=reason}
  ContextPtr.update(0.1)
end
-- RuntimeCore runs before the panel; the B568 development trace loads its real modules.
include = function(name)
  if name == "RuntimeCore" then return end
  assert(name == "SafeCallbacks" or name == "ReadFailure" or name == "ExpeditionTrainingDiagnostics")
  assert(loadstring(sources[name]))()
end
local control = {}
function widget() return setmetatable({children={}}, {__index=control}) end
function control:GetChildren() return self.children end
function control:AddChildAtIndex(child, index)
  child:ChangeParent(self)
  table.remove(self.children)
  table.insert(self.children, index+1, child)
end
function control:ChangeParent(parent)
  if self.parent then
    for i,v in ipairs(self.parent.children) do
      if v == self then table.remove(self.parent.children,i); break end
    end
  end
  self.parent=parent
  table.insert(parent.children,self)
end
function control:SetTexture(value) self.texture=value end
function control:SetText(value) self.text=value end
function control:SetIcon(value,size) self.icon=value; self.iconSize=size end
function control:SetHide(value) self.hidden=value end
function control:IsHidden() return self.hidden end
function control:SetDisabled(value) self.disabled=value end
function control:SetVisState(value) self.vis=value end
function control:SetAlpha(value) self.alpha=value end
function control:SetOffsetX(value) self.x=value end
function control:SetOffsetY(value) self.y=value end
function control:SetTruncateWidth(value) self.truncate=value end
function control:SetToolTipString(value) self.tooltip=value end
function control:RegisterCallback(button, callback) assert(button==1); self.click=callback end
function control:CalculateSize() end
function control:GetSizeX() return self.fixedWidth or (self.text and 6*#self.text) or 200+#self.children*56 end
function control:SetSizeX(value) self.width=value end
Controls = {}
for _,id in ipairs({"Window","Backdrop","ScreenAnimIn","Readout","HUDCount","Parking","OpenButton","LaunchItem","Cities",
                    "CityScroll","ModalBG","ModalScreenTitle","ModalScreenClose","YieldsContainer","Confirm","Undo","Available","Total","Notice"}) do Controls[id]=widget() end
function Controls.Cities:DestroyAllChildren() for i=#rows,1,-1 do rows[i]=nil end end
Controls.Window:SetHide(true)
screenWidth=1512
Controls.Backdrop:SetHide(true)
function Controls.ScreenAnimIn:SetToBeginning() self.reset=true end
function Controls.ScreenAnimIn:Play() assert(self.reset); self.played=true end
top, trade, envoy, launch, otherButton, backing, tile = widget(),widget(),widget(),widget(),widget(),widget(),widget()
trade:ChangeParent(top); envoy:ChangeParent(top); otherButton:ChangeParent(launch)
Controls.Readout:ChangeParent(Controls.Parking); Controls.LaunchItem:ChangeParent(Controls.Parking)
hosts = {["/InGame/TopPanel/StaticInfoStack"]=top, ["/InGame/TopPanel/TradeRoutes"]=trade,
         ["/InGame/LaunchBar/ButtonStack"]=launch, ["/InGame/LaunchBar/LaunchBacking"]=backing,
         ["/InGame/LaunchBar/LaunchBackingTile"]=tile}
changed = 0
LuaEvents = {LaunchBar_Resize=function(width) assert(backing.width==width+116 and tile.width==width-20) end,
  SPC_ManagementCapacityChanged=function() changed=changed+1 end}
local screens=widget()
hosts["/InGame/Screens"]=screens
UIManager={queue=nil}
function UIManager:GetScreenSizeVal() return screenWidth, 900 end
function UIManager:IsInPopupQueue(context) return self.queue==context end
function UIManager:QueuePopup(context,priority,parameters)
  assert(self.queue==nil and context.parent==screens and priority==PopupPriority.Low)
  assert(parameters.RenderAtCurrentParent and parameters.InputAtCurrentParent and parameters.AlwaysVisibleInQueue)
  self.queue=context
end
function UIManager:DequeuePopup(context)
  assert(self.queue==context)
  self.queue=nil
end
ContextPtr = {hidden=true, SetHide=function(self, hidden) self.hidden=hidden end,
  ChangeParent=function(self,parent) self.parent=parent end,
  SetInputHandler=function(self,f,modal) assert(modal);self.input=f end,
  LookUpControl=function(self,path) return hosts[path] end,
  SetInitHandler=function(self,fn) self.init=fn end, SetShutdown=function(self,fn) self.stop=fn end,
  SetUpdate=function(self,fn) self.update=fn end, ClearUpdate=function(self) self.update=nil end}
rows = {}
function ContextPtr:BuildInstanceForControl(name, row, parent)
  if name=="CapacityAbility" then
    assert(parent==rows.slot.Abilities)
    for _,id in ipairs({"Line","AbilityName","AbilityState"}) do row[id]=widget() end
    return
  end
  if name=="CapacityLevelSlot" then
    assert(parent==rows.building.Slots)
    for _,id in ipairs({"Slot","Header","InstitutionIcon","InstitutionName","Arrival","Abilities","Fade"}) do row[id]=widget() end
    rows.slot=row
    return
  end
  assert(name=="CapacityCityRow" and parent==Controls.Cities)
  for _,id in ipairs({"Root","Card","Emblem","Name","Title","Levels","Status","Slots","Minus","Plus","Points",
                      "Path1","Path2","Path3","Path4"}) do row[id]=widget() end
  rows.building=row
  table.insert(rows,row)
end
-- Compact "vis:state:arrival" view of one city's four slots.
function slots(row)
  local out={}
  for i,slot in ipairs(row.slots) do
    assert(slot.Slot.disabled, "slots are display-only")
    local state=slot.abilities[1].AbilityState.text
    for _,ability in ipairs(slot.abilities) do assert(ability.AbilityState.text==state) end
    state=state:gsub("%[COLOR:ResGoldLabelCS%]",""):gsub("%[ENDCOLOR%]",""):gsub("LOC_SPC_CAP_ABILITY_","")
    out[i]=slot.Slot.vis..":"..state..":"..slot.Arrival.text..(slot.Fade:IsHidden() and "" or ":fade")
  end
  return table.concat(out,",")
end
"""


class PanelFixture(unittest.TestCase):
    trace = False

    def setUp(self):
        self.lua = LuaRuntime()
        texts = self.lua.eval("{}")
        with closing(sqlite3.connect(":memory:")) as db:
            db.execute("create table LocalizedText(Language, Tag, Text)")
            for path in sorted((MOD / "Text").glob("*.sql")):
                db.executescript(path.read_text().replace("INSERT OR REPLACE INTO", "INSERT INTO"))
            for tag, text in db.execute("select Tag, Text from LocalizedText where Language='zh_Hans_CN' "
                                        "and Tag like 'LOC_SPC_%_INSTITUTION_%' order by rowid"):
                texts[tag] = text
        self.lua.globals().texts = texts
        self.lua.execute("sources = {}")
        modules = ["SafeCallbacks", "ReadFailure"]
        if self.trace:
            modules.append("ExpeditionTrainingDiagnostics")
        for name in modules:
            self.lua.globals().sources[name] = (MOD / (name + ".lua")).read_text()
        self.lua.execute(MODEL)
        self.lua.execute((MOD / "RuntimeCore.lua").read_text())
        self.lua.execute(PANEL.with_suffix(".lua").read_text())


class CapacityWindow(PanelFixture):
    """B633. Ship the same list, handover and counter behavior without diagnostics."""

    def test_both_locales_keep_all_ability_headings_and_hide_city_metrics(self):
        from test_current_localization import localized_rows

        # The window extracts the card titles from the actual translated tooltips.
        # It has no city metrics. Both Research IV slots belong to city details.
        expected = {
            "zh_Hans_CN": [
                ["基础专家支持|科研指导（科研网络）", "人才培养", "跨学科研究|学以致用", "科研基础设施|学术协作（科研网络）|学术传统|洞见突破"],
                ["基础专家支持", "文艺赞助", "时代对话|风雅熏陶", "意义延展|巨作启迪|人文考察团"],
                ["基础专家支持", "同业制度", "商业化|资本投资", "发展投资|资产重组|商业信誉"],
                ["基础专家支持", "专业分工", "标准化|施工队", "工程传统|工程实践|巨构工程学"],
            ],
            "en_US": [
                ["Basic Specialist Support|Research Guidance (Research network)", "Scholarly Training",
                 "Interdisciplinary Research|Applied Learning",
                 "Research Infrastructure|Academic Exchange (Research network)|Academic Tradition|Insight Breakthrough"],
                ["Basic Specialist Support", "Arts Patronage", "Dialogue of Eras|Cultivated Taste",
                 "Meaning Extension|Great Works Inspiration|Humanities Expedition"],
                ["Basic Specialist Support", "Trade Associations", "Commercialization|Capital Investment",
                 "Development Investment|Asset Restructuring|Commercial Reputation"],
                ["Basic Specialist Support", "Division of Labor", "Standardization|Construction Crews",
                 "Engineering Tradition|Engineering Practice|Macro-Engineering"],
            ],
        }
        manifest = ET.parse(MOD / "SpecializationP0.modinfo")
        self.lua.execute("Events.LoadGameViewStateDone.fire()")
        for language, strings in localized_rows(manifest, "InGameActions").items():
            self.lua.globals().texts = self.lua.table_from(strings)
            self.lua.execute("Controls.OpenButton.click(); reply(true, sampleView())")
            for i, kind in enumerate(("RESEARCH", "CULTURE", "COMMERCE", "INDUSTRY"), 1):
                slots = self.lua.globals().rows[i].slots
                self.assertEqual(len(slots), 4)
                for level, names in enumerate(expected[language][i - 1], 1):
                    with self.subTest(language=language, kind=kind, level=level):
                        slot = slots[level]
                        actual = [slot.abilities[j].AbilityName.text for j in range(1, len(slot.abilities) + 1)]
                        self.assertEqual(actual, names.split("|"))
                        key = f"LOC_SPC_{kind}_INSTITUTION_{level}"
                        body = strings[key + "_HELP"].replace("@SPC_METRIC@", "").replace("@SPC_METRIC_INSIGHT@", "")
                        self.assertEqual(slot.Slot.tooltip, strings[key] + "[NEWLINE][NEWLINE]" + body)
            self.lua.execute("Controls.OpenButton.click()")

    def test_loss_handover_and_return_use_current_roster(self):
        from test_management_capacity import capacity_request, runtime
        from test_network_details import cross

        ui, game = self.lua, runtime()
        capacity_request(game)
        game.execute("""
          points=22
          cities={}
          for _,id in ipairs({65536,327681,196610,262147,393220})do cities[id]=fixtureCity(id)end
          assert(set({[65536]=4,[327681]=4,[196610]=4,[393220]=4}))
          C.Tick(0)
          shared.EffectiveFacts.Read=function(pid,c)
            return {specialization='COMMERCE',potential=4,active=eff(c:GetID())}
          end
        """)

        def publish():
            ui.execute("ExposedMembers.SPC_P0.CapacitySummary=...;Events.GameCoreEventPublishComplete.fire()",
                       cross(ui, game.eval("shared.CapacitySummary")))

        def deliver():
            game.execute("request(0,...)", cross(game, ui.eval("packets[#packets]")))
            ui.execute("ExposedMembers.SPC_P0.CapacityReply=...;ContextPtr.update(0.1)",
                       cross(ui, game.eval("shared.CapacityReply")))

        publish()
        ui.execute("Events.LoadGameViewStateDone.fire();Controls.OpenButton.click()")
        deliver()
        ui.execute("""
          assert(#rows==5 and rows[5].Points.text=='4 / 4' and Controls.Available.text=='LOC_SPC_CAP_FREE6')
          Controls.ModalScreenClose.click()
        """)
        game.execute("cities[393220]=nil;Events.CityRemovedFromMap.Fire(0,393220)")
        publish()
        ui.execute("""
          activeTurn=false;Controls.OpenButton.click()
          assert(#packets==1 and not ContextPtr.update and #rows==0 and Controls.Available.text=='')
          assert(Controls.Total.text=='' and Controls.Notice.text=='LOC_SPC_CAP_WAIT_TURN')
          assert(Controls.Confirm.disabled and Controls.Undo.disabled)
          for i=1,30 do Events.GameCoreEventPublishComplete.fire()end
          assert(#packets==1 and Controls.Readout.tooltip=='LOC_SPC_CAP_HUD12/22')
          turn=turn+1;activeTurn=true;Events.LocalPlayerTurnBegin.fire();Events.LocalPlayerTurnBegin.fire()
          assert(#packets==1 and not ContextPtr.update and #rows==0)
        """)
        game.execute("nextTurn()")
        publish()
        ui.execute("""
          assert(#packets==2 and packets[2].Action=='CAPACITY_READ' and #rows==0)
        """)
        deliver()
        ui.execute("""
          assert(#rows==4 and Controls.Available.text=='LOC_SPC_CAP_FREE10')
          Controls.ModalScreenClose.click();activeTurn=false;Controls.OpenButton.click()
          assert(#rows==0 and #packets==2)
        """)
        game.execute("cities[458756]=fixtureCity(458756);nextTurn()")
        ui.execute("turn=turn+1")
        publish()
        ui.execute("assert(#packets==2 and not ContextPtr.update)")
        ui.execute("activeTurn=true;Events.LocalPlayerTurnBegin.fire();assert(#packets==3)")
        deliver()
        ui.execute("""
          assert(#rows==5 and rows[5].Name.text=='LOC_CITY_NAME_458756' and rows[5].Points.text=='0 / 4')
          assert(Controls.Available.text=='LOC_SPC_CAP_FREE10' and not rows[5].Plus.disabled)
          rows[5].Plus.click();Events.LocalPlayerTurnBegin.fire()
          assert(#packets==3 and not Controls.Confirm.disabled)
          Controls.Confirm.click()
          assert(packets[4].Action=='CAPACITY_SET' and packets[4].Allocations=='458756:1')
        """)
        deliver()
        publish()
        ui.execute("""
          assert(changed==1 and #packets==4 and Controls.Available.text=='LOC_SPC_CAP_FREE9')
          assert(rows[5].Points.text=='1 / 4' and Controls.Readout.tooltip=='LOC_SPC_CAP_HUD13/22')
          assert(rows[5].Levels.text=='LOC_SPC_CAP_CITY_LEVELS4/0')
          Controls.ModalScreenClose.click();activeTurn=false;Controls.OpenButton.click()
          turn=turn+1;activeTurn=true;Events.LocalPlayerTurnBegin.fire()
          assert(#packets==4 and #rows==0 and not ContextPtr.update)
        """)
        game.execute("turn=turn+1;Events.GovernorPointsChanged.Fire(0)")
        publish()
        ui.execute("assert(#packets==4 and #rows==0)")
        game.execute("C.Tick(0);Events.CityRemovedFromMap.Fire(0,393220)")
        publish()
        ui.execute("assert(#packets==5 and packets[5].Action=='CAPACITY_READ')")
        deliver()
        ui.execute("""
          assert(#rows==5 and rows[5].Levels.text=='LOC_SPC_CAP_CITY_LEVELS4/1')
          assert(rows[5].Status.text=='LOC_SPC_CAP_STATUS_SETTLED')
          assert(Controls.Available.text=='LOC_SPC_CAP_FREE9' and Controls.Readout.tooltip=='LOC_SPC_CAP_HUD13/22')
          rows[5].Plus.click()
          for i=1,12 do Events.GameCoreEventPublishComplete.fire();Events.LocalPlayerTurnBegin.fire()end
          assert(#packets==5 and changed==1 and rows[5].Points.text=='2 / 4' and not Controls.Confirm.disabled)
        """)

    def test_open_before_completion_and_no_duplicate_on_synchronous_publication(self):
        self.lua.execute("""
          ExposedMembers.SPC_P0.CapacitySummary=nil
          Events.LoadGameViewStateDone.fire();Controls.OpenButton.click()
          assert(#packets==0 and not ContextPtr.update and Controls.Confirm.disabled)
          local summary={owner=1,revision=2,used=0,total=10,completedTurn=turn}
          ExposedMembers.SPC_P0.CapacitySummary=summary
          Events.GameCoreEventPublishComplete.fire();assert(#packets==0)
          summary.owner=0;summary.completedTurn=turn-1;summary.revision=3
          Events.GameCoreEventPublishComplete.fire();assert(#packets==0)
          Controls.ModalScreenClose.click()
          summary.completedTurn=turn;summary.revision=4
          for i=1,100 do Events.GameCoreEventPublishComplete.fire()end
          assert(#packets==0)
          activeTurn=false;Controls.OpenButton.click()
          local send=UI.RequestPlayerOperation
          UI.RequestPlayerOperation=function(...)
            send(...);assert(#packets==1);Events.GameCoreEventPublishComplete.fire()
          end
          -- The HUD has already drawn this revision. An unchanged published
          -- summary is enough once the local player can act.
          activeTurn=true;Events.GameCoreEventPublishComplete.fire()
          Events.LocalPlayerTurnBegin.fire()
          assert(#packets==1 and ContextPtr.update and packets[1].Action=="CAPACITY_READ")
          reply(true,sampleView())
          assert(#rows==5 and not ExposedMembers.SPC_CapacityUIFailure)
        """)

    def test_close_and_late_read_never_restore_an_old_list(self):
        self.lua.execute("""
          Events.LoadGameViewStateDone.fire();Controls.OpenButton.click();reply(true,sampleView())
          Controls.ModalScreenClose.click();Controls.OpenButton.click()
          local old=packets[2].Token
          assert(#rows==0 and Controls.Available.text=='' and ContextPtr.update)
          Controls.ModalScreenClose.click();assert(not ContextPtr.update)
          Controls.OpenButton.click()
          assert(#packets==3 and packets[3].Token~=old)
          ExposedMembers.SPC_P0.CapacityReply={token=old,ok=true,view=sampleView()}
          ContextPtr.update(0.1);assert(#rows==0 and ContextPtr.update)
          ContextPtr.update(11)
          assert(not ContextPtr.update and #rows==0 and Controls.Notice.text=='LOC_SPC_CAP_NO_RESPONSE')
          assert(Controls.Total.text=='' and Controls.Available.text=='' and Controls.Confirm.disabled)
          assert(ExposedMembers.SPC_CapacityUIFailure.token==packets[3].Token)
          Controls.ModalScreenClose.click();activeTurn=false;Controls.OpenButton.click()
          Controls.ModalScreenClose.click();activeTurn=true;Events.LocalPlayerTurnBegin.fire()
          assert(#packets==3 and not ContextPtr.update)
          Controls.OpenButton.click();reply(false,nil,'READ_DOWN')
          assert(#packets==4 and #rows==0 and Controls.Notice.text:find('LOC_SPC_CAP_READ_FAILED',1,true))
          Controls.ModalScreenClose.click();activeTurn=false;Controls.OpenButton.click()
          ContextPtr.stop();assert(not Events.LocalPlayerTurnBegin.fire and #packets==4)
        """)

    def test_turn_begin_cannot_drop_or_repeat_a_submission(self):
        self.lua.execute("""
          Events.LoadGameViewStateDone.fire();Controls.OpenButton.click();reply(true,sampleView())
          rows[4].Plus.click();Controls.Confirm.click();Controls.ModalScreenClose.click()
          assert(#packets==2 and packets[2].Action=='CAPACITY_SET' and ContextPtr.update)
          activeTurn=false;Controls.OpenButton.click();assert(#rows==0 and Controls.Confirm.disabled)
          activeTurn=true;Events.LocalPlayerTurnBegin.fire()
          assert(#packets==2 and Controls.Notice.text=='LOC_SPC_CAP_SUBMITTING')
          reply(true,sampleView(1))
          assert(changed==1 and #rows==5 and rows[4].Points.text=='1 / 4')
          rows[4].Plus.click();Controls.Confirm.click();ContextPtr.update(11)
          for i=1,30 do Events.LocalPlayerTurnBegin.fire()end
          assert(changed==1 and #packets==3 and not Controls.Confirm.disabled)
          assert(rows[4].Points.text=='2 / 4' and Controls.Notice.text=='LOC_SPC_CAP_NO_RESPONSE')
          -- Only another explicit confirmation can send the draft. A hidden reply
          -- still signals the change, without seeding the next window with rows.
          Controls.Confirm.click();Controls.ModalScreenClose.click();reply(true,sampleView(2))
          assert(changed==2 and #packets==4 and not ContextPtr.update and #rows==0)
          Controls.OpenButton.click()
          assert(#packets==5 and packets[5].Action=='CAPACITY_READ' and #rows==0)
        """)

    def test_trade_style_counter_and_owner_tooltip(self):
        self.lua.execute("""
          Events.LoadGameViewStateDone.fire()
          local function check(owner,revision,used,total,label,tooltip)
            ExposedMembers.SPC_P0.CapacitySummary={owner=owner,revision=revision,used=used,total=total}
            Events.GameCoreEventPublishComplete.fire()
            assert(Controls.HUDCount.text==label and Controls.Readout.tooltip==tooltip)
          end
          check(0,2,12,22,'[COLOR_GREEN]12[ENDCOLOR]/22','LOC_SPC_CAP_HUD12/22')
          check(0,3,22,22,'22/22','LOC_SPC_CAP_HUD22/22')
          check(0,4,23,22,'[COLOR_RED]23[ENDCOLOR]/22','LOC_SPC_CAP_HUD23/22')
          check(3,5,2,8,'-','LOC_SPC_CAP_TITLE')
          check(0,5,0,0,'0/0','LOC_SPC_CAP_HUD0/0')
          ExposedMembers.SPC_P0.CapacitySummary=nil;Events.GameCoreEventPublishComplete.fire()
          assert(Controls.HUDCount.text=='-' and Controls.Readout.tooltip=='LOC_SPC_CAP_TITLE' and #packets==0)
        """)


class CapacityPreview(PanelFixture):
    trace = True

    def test_placement_and_repeat_load_then_shutdown(self):
        self.lua.execute("""
          Events.LoadGameViewStateDone.fire(); Events.LoadScreenClose.fire(); ContextPtr.init(true)
          assert(#top.children==3 and top.children[1]==trade and top.children[2]==Controls.Readout and top.children[3]==envoy)
          assert(#launch.children==2 and launch.children[1]==otherButton and launch.children[2]==Controls.LaunchItem)
          assert(Controls.Window:IsHidden() and not Controls.Readout.click and Controls.HUDCount.text=="[COLOR_GREEN]6[ENDCOLOR]/10")
          ExposedMembers.SPC_P0.CapacitySummary={owner=0,revision=2,used=7,total=11,completedTurn=turn}
          Events.GameCoreEventPublishComplete.fire(); assert(Controls.HUDCount.text=="[COLOR_GREEN]7[ENDCOLOR]/11")
          assert(not ContextPtr.hidden, "visible HUD siblings do not imply a visible panel context")
          ContextPtr.hidden=true
          Controls.OpenButton.click(); assert(not ContextPtr.hidden and not Controls.Window:IsHidden())
          assert(UIManager.queue==ContextPtr and not Controls.Backdrop:IsHidden() and Controls.ScreenAnimIn.played)
          assert(#packets==1 and packets[1].Action=="CAPACITY_READ" and packets[1].OnStart=="SPC_P0_Request")
          reply(true,sampleView())
          local esc={GetMessageType=function() return KeyEvents.KeyUp end,GetKey=function() return Keys.VK_ESCAPE end}
          assert(ContextPtr.input(esc) and UIManager.queue==nil and Controls.Window:IsHidden() and Controls.Backdrop:IsHidden())
          assert(not ContextPtr.input(esc))
          Controls.OpenButton.click(); assert(UIManager.queue==ContextPtr and #packets==2)
          Controls.OpenButton.click(); assert(UIManager.queue==nil and Controls.Window:IsHidden())
          ContextPtr.stop()
          assert(#top.children==2 and top.children[2]==envoy and #launch.children==1)
          assert(not Events.LoadGameViewStateDone.fire and not Events.LoadScreenClose.fire and not Events.GameCoreEventPublishComplete.fire)
          assert(not Events.LocalPlayerTurnBegin.fire and not ContextPtr.update)
        """)

    def test_drafts_apply_only_on_confirmed_reply(self):
        self.lua.execute("""
          Events.LoadGameViewStateDone.fire(); Controls.OpenButton.click()
          assert(#rows==0 and Controls.Notice.text=="LOC_SPC_CAP_LOADING" and Controls.Confirm.disabled)
          reply(true,sampleView()); assert(ContextPtr.update==nil)
          assert(#rows==5 and #rows[1].slots==4 and #rows[5].slots==0 and Controls.Undo.disabled)
          assert(Controls.Notice.text=="LOC_SPC_CAP_PREVIEW_NOTE")
          assert(rows[1].Emblem.icon=="ICON_DISTRICT_CAMPUS" and rows[4].Emblem.icon=="ICON_DISTRICT_INDUSTRIAL_ZONE")
          assert(rows[1].Name.text=="LOC_CITY_NAME_WASHINGTON")
          assert(rows[1].Title.text=="LOC_SPC_CAP_CITY_TITLELOC_SPC_LEVEL_RESEARCH")
          -- A city without a specialization can still take capacity; it shows no levels.
          assert(rows[5].Emblem.icon=="ICON_DISTRICT_CITY_CENTER" and rows[5].Title.text=="LOC_SPC_CAP_CITY_UNSPECIALIZED")
          assert(rows[5].Path1.hidden and rows[5].Levels.text=="" and rows[5].Status.text=="LOC_SPC_CAP_STATUS_IDLE")
          local s3=rows[1].slots[3]
          assert(s3.InstitutionIcon.icon=="ICON_SPC_LEVEL_RESEARCH_3" and s3.InstitutionName.text=="学术联合会")
          assert(s3.InstitutionIcon.iconSize==24)
          -- The gold rim of an active slot pushes its title band down by one unit.
          assert(rows[1].slots[1].Header.y==4 and s3.Header.y==3)
          assert(s3.InstitutionName.truncate==204-52-6*#s3.Arrival.text-8 and rows[1].slots[1].InstitutionName.truncate==204-52)
          assert(#s3.abilities==2 and s3.abilities[1].AbilityName.text=="跨学科研究" and s3.abilities[2].AbilityName.text=="学以致用")
          assert(not s3.Slot.tooltip:find("@SPC_METRIC@",1,true) and s3.Slot.tooltip:find("学术联合会",1,true)==1)
          local counts={}
          for _,row in ipairs(rows) do for _,slot in ipairs(row.slots) do counts[#counts+1]=#slot.abilities end end
          assert(table.concat(counts,"")=="2124112311231123", table.concat(counts,"")) -- D0068 added 洞见突破 to Research IV; D0072 科研指导 to Research I
          -- Washington: institution I established, 2 points arrived, 3 allocated.
          assert(slots(rows[1])=="4:ACTIVE:,3:UNBUILT:LOC_SPC_CAP_ARRIVED,3:UNBUILT:LOC_SPC_CAP_ARRIVES1,3:UNBUILT::fade", slots(rows[1]))
          assert(rows[1].slots[2].InstitutionIcon.alpha<1 and rows[1].slots[1].InstitutionIcon.alpha==1)
          assert(rows[1].Levels.text=="LOC_SPC_CAP_CITY_LEVELS1/1" and rows[1].Status.text=="LOC_SPC_CAP_STATUS_GROWING")
          assert(rows[1].Points.text=="3 / 4")
          -- Boston: three institutions, one point arrived.
          assert(slots(rows[2])=="4:ACTIVE:,3:INACTIVE:,3:INACTIVE:,3:UNBUILT::fade", slots(rows[2]))
          assert(rows[4].Status.text=="LOC_SPC_CAP_STATUS_IDLE" and rows[4].Minus.disabled)
          assert(rows[2].Status.text=="LOC_SPC_CAP_STATUS_SETTLED")
          rows[1].Plus.click(); assert(rows[1].Points.text=="4 / 4" and rows[1].Plus.disabled)
          assert(rows[1].slots[4].Arrival.text=="LOC_SPC_CAP_ARRIVES2")
          assert(rows[1].Status.text=="LOC_SPC_CAP_STATUS_UNCONFIRMED")
          assert(Controls.Available.text=="LOC_SPC_CAP_FREE3" and #packets==1, "a draft sends nothing")
          Controls.Undo.click(); assert(rows[1].Points.text=="3 / 4")
          for i=1,4 do rows[4].Plus.click() end
          assert(slots(rows[4])=="3:INACTIVE:LOC_SPC_CAP_ARRIVES1,3:INACTIVE:LOC_SPC_CAP_ARRIVES2,"..
            "3:INACTIVE:LOC_SPC_CAP_ARRIVES3,3:INACTIVE:LOC_SPC_CAP_ARRIVES4", slots(rows[4]))
          assert(Controls.Available.text=="LOC_SPC_CAP_FREE0" and rows[2].Plus.disabled and rows[5].Plus.disabled)
          -- Confirm sends only the changed cities and locks the window until Gameplay replies.
          Controls.Confirm.click()
          assert(#packets==2 and packets[2].Action=="CAPACITY_SET" and packets[2].Allocations=="4:4")
          assert(Controls.Confirm.disabled and Controls.Undo.disabled and rows[4].Minus.disabled)
          assert(Controls.Notice.text=="LOC_SPC_CAP_SUBMITTING" and changed==0)
          reply(true,sampleView(4))
          assert(changed==1 and rows[4].Status.text=="LOC_SPC_CAP_STATUS_GROWING" and Controls.Confirm.disabled)
          assert(Controls.Notice.text=="LOC_SPC_CAP_PREVIEW_NOTE")
          -- New York: three institutions, two points arrived; withdraw one, then close: nothing is sent.
          rows[3].Minus.click()
          assert(slots(rows[3])=="4:ACTIVE:,4:ACTIVE:LOC_SPC_CAP_WITHDRAW,3:INACTIVE:,3:UNBUILT::fade", slots(rows[3]))
          Controls.ModalScreenClose.click(); assert(#packets==2)
          Controls.OpenButton.click(); assert(#packets==3 and packets[3].Action=="CAPACITY_READ")
          reply(true,sampleView(4)); assert(rows[3].Points.text=="2 / 4")
        """)

    def test_development_trace_reaches_the_b205_ring(self):
        """B568: the window's send, reply, timeout and HUD steps land in the real B205 ring."""
        self.lua.execute("""
          Events.LoadGameViewStateDone.fire(); Controls.OpenButton.click(); reply(true,sampleView())
          rows[4].Plus.click(); Controls.Confirm.click()
          reply(false,sampleView(),"CityProgressionStore: CAPACITY_POOL_EXCEEDED")
          rows[4].Plus.click(); Controls.Confirm.click(); ContextPtr.update(11)
          local lines={}
          for _,e in ipairs(ExposedMembers.SPC_B205TrainingTrace.entries) do lines[#lines+1]=e.line end
          local text=table.concat(lines,string.char(10))
          local function has(p) assert(text:find(p,1,true), p..string.char(10)..text) end
          has("stage=CAPACITY_UI_SEND"); has("requestAction=CAPACITY_SET requestAccepted=true")
          has("reason=CAPACITY_POOL_EXCEEDED"); has("point=TIMEOUT")
          has("requestAction=CAPACITY_READ requestResult=true")
          has("traceRole=CAPACITY_UI")
        """)

    def test_rejected_or_lost_reply_keeps_allocations(self):
        self.lua.execute("""
          Events.LoadGameViewStateDone.fire(); Controls.OpenButton.click(); reply(true,sampleView())
          rows[4].Plus.click(); Controls.Confirm.click()
          reply(false,sampleView(),"CityProgressionStore: CAPACITY_POOL_EXCEEDED")
          assert(changed==0 and Controls.Notice.text=="LOC_SPC_CAP_FAILEDLOC_SPC_CAP_REASON_POOL", Controls.Notice.text)
          assert(rows[4].Points.text=="0 / 4" and Controls.Confirm.disabled)
          rows[4].Plus.click(); Controls.Confirm.click()
          ContextPtr.update(11); assert(ContextPtr.update==nil and Controls.Notice.text=="LOC_SPC_CAP_NO_RESPONSE")
          assert(not Controls.Confirm.disabled, "the draft survives a lost reply")
          ExposedMembers.SPC_P0.CapacityReply={token="stale",ok=true,view=sampleView(4)}
          Controls.Confirm.click(); ContextPtr.update(0.1); assert(ContextPtr.update~=nil and changed==0)
        """)

    def test_layout_follows_screen_width_without_crossing_paths(self):
        self.lua.execute("""
          Events.LoadGameViewStateDone.fire(); Controls.OpenButton.click(); reply(true,sampleView())
          local function check(card,gap,slot)
            for _,row in ipairs(rows) do
              assert(row.Card.width==card and row.Root.width==card+4*(gap+slot), row.Root.width)
              local left=card
              for level,s in ipairs(row.slots) do
                local path=row["Path"..level]
                assert(path.x==left and path.width==gap, "path fills only the gap")
                assert(s.Slot.x==left+gap and s.Slot.width==slot)
                left=s.Slot.x+slot
              end
            end
          end
          check(300,28,204)
          assert(Controls.Window.width==1228+64, "window hugs the rows")
          Controls.ModalScreenClose.click(); screenWidth=1024; Controls.OpenButton.click(); reply(true,sampleView())
          check(240,20,174)
          assert(rows[1].Root.width<=1024-8 and Controls.Window.width==1024)
        """)

    def test_scope_and_late_hud_container(self):
        self.lua.execute("""
          eligible=false; Events.LoadGameViewStateDone.fire()
          assert(#launch.children==1 and #top.children==2)
          eligible=true; hosts["/InGame/TopPanel/StaticInfoStack"]=nil
          Events.LoadGameViewStateDone.fire(); assert(#launch.children==2 and #top.children==2)
          hosts["/InGame/TopPanel/StaticInfoStack"]=top; Events.LoadScreenClose.fire()
          assert(#top.children==3 and #launch.children==2)
        """)

    def test_packaging_strings_and_display_only_top(self):
        import re
        xml = PANEL.with_suffix(".xml")
        tree = ET.parse(xml)
        window = tree.find(".//Container[@ID='Window']")
        self.assertEqual(window.get("Anchor"), "C,C")
        self.assertEqual(window.get("Size"), "parent,768")
        self.assertEqual(window.get("MinSize"), "1024,768")
        self.assertIsNotNone(window.find("./Container[@Style='ModalScreenWide']"))
        self.lua.execute("""
          assert(Controls.ModalBG.texture=="Governors_BackgroundTile_ScreenFill")
          assert(Controls.ModalScreenTitle.text=="LOC_SPC_CAP_TITLE" and Controls.YieldsContainer:IsHidden())
        """)
        self.assertEqual(tree.find(".//Container[@ID='Backdrop']").get("Style"), "FullScreenVignetteConsumer")
        hud = tree.find(".//Grid[@ID='Readout']")
        self.assertIsNotNone(hud)
        self.assertFalse(any("Button" in node.tag for node in hud.iter()))
        self.assertTrue(tree.find(".//Container[@ID='LaunchItem']/Button").get("Size") == "49,49")
        manifest = ET.parse(MOD / "SpecializationP0.modinfo")
        prefix = "UI/ManagementCapacityPreview"
        self.assertEqual([prefix + ".xml"], [n.text for n in manifest.findall(
            ".//AddUserInterfaces[@id='SPC_ManagementCapacityPreview']/File")])
        self.assertFalse(any(prefix in (n.text or "") for n in manifest.findall(".//AddGameplayScripts/File")))
        text_file = "Text/ManagementCapacityPreview.sql"
        self.assertIn(text_file, [n.text for n in manifest.findall(".//UpdateText/File")])
        required = {prefix + ".xml", prefix + ".lua", text_file}
        self.assertLessEqual(required, {n.text for n in manifest.findall("./Files/File")})
        with closing(sqlite3.connect(":memory:")) as db:
            db.execute("create table LocalizedText(Language, Tag, Text, primary key(Language,Tag))")
            db.executescript((MOD / text_file).read_text())
            tags = set(re.findall(r"LOC_SPC_CAP_[A-Z_]*[A-Z]", xml.read_text()+PANEL.with_suffix(".lua").read_text()))
            tags.discard("LOC_SPC_CAP_ABILITY")
            tags |= {f"LOC_SPC_CAP_ABILITY_{state}" for state in ("ACTIVE", "INACTIVE", "UNBUILT")}
            for language in ("zh_Hans_CN", "en_US"):
                hud, = db.execute("select Text from LocalizedText where Language=? and Tag='LOC_SPC_CAP_HUD'",
                                  (language,)).fetchone()
                used, total, space, source = hud.split("[NEWLINE]")
                self.assertTrue(used.startswith("{1_Used}") and total.startswith("{2_Total}"))
                self.assertIn("[ICON_DISTRICT_GOVERNMENT]", used)
                self.assertIn("[ICON_DISTRICT_GOVERNMENT]", total)
                self.assertEqual(space, "")
                self.assertIn("总督头衔" if language == "zh_Hans_CN" else "Governor Title", source)
                self.assertEqual(tags, {row[0] for row in db.execute(
                    "select Tag from LocalizedText where Language=? and length(Text)>0", (language,))})


if __name__ == "__main__":
    unittest.main()
