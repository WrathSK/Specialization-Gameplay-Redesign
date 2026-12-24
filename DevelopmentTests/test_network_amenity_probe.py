"""B579 amenity probe: two sets of three carriers, the click cycle, report and log. LOCAL only;
the native amenity result is USER_GAME_TEST_REQUIRED."""
from pathlib import Path
import sqlite3
import unittest

from lupa.lua51 import LuaRuntime

ROOT = Path(__file__).resolve().parents[1]
M = ROOT / 'Mod'

HARNESS = """
logs={};shown=nil;ExposedMembers={}
function include(n) if n=='ExpeditionTrainingDiagnostics' then
 SPCExpeditionTrainingDiagnostics={New=function()return {Record=function(s,d)logs[#logs+1]=d end}end} end end
local function event()local e={fns={}};function e.Add(f)e.fns[#e.fns+1]=f end
 function e.Remove(f)for i,g in ipairs(e.fns)do if g==f then table.remove(e.fns,i)end end end
 function e.Fire(...)for _,f in ipairs(e.fns)do f(...)end end;return e end
Events={PlayerTurnDeactivated=event(),LocalPlayerTurnEnd=event(),LocalPlayerTurnBegin=event(),LoadScreenClose=event()}
GameEvents={PlayerTurnStarted=event(),SPC_NetworkAmenityProbe=event()}
turn=10;Game={GetCurrentGameTurn=function()return turn end,GetLocalPlayer=function()return 0 end}
Locale={Lookup=function(s)return s end};GameInfo={Happinesses={[1]={Name='CONTENT'},[2]={Name='SAD'}}}
PlayerOperations={EXECUTE_SCRIPT=1}
live=true -- native total follows the carriers
local function city(id,name,base)
 local c={id=id,present={},luxury=2,base=base}
 local function count()local n=0;for _ in pairs(c.present)do n=n+1 end;return n end
 local growth={GetHappinessGrowthModifier=function()return -15 end,GetAmenities=function()return c.base+c.luxury-(live and count() or 0)end,GetAmenitiesNeeded=function()return 3 end,
  GetHappiness=function()return count()>1 and 2 or 1 end,GetAmenitiesFromLuxuries=function()return c.luxury end,
  GetAmenitiesFromEntertainment=function()return live and -count() or 0 end}
 function c:GetID()return id end;function c:GetOwner()return 0 end;function c:GetName()return name end
 function c:GetPopulation()return 5 end;function c:GetGrowth()return growth end
 function c:GetBuildings()return c end;function c:GetBuildQueue()return c end
 return c
end
cities={city(1,'A',3),city(2,'B',1)}
local list={FindID=function(_,id)return cities[id]end,Members=function()return ipairs(cities)end}
Players={[0]={GetCities=function()return list end}}
selected=1;UI={GetHeadSelectedCity=function()return cities[selected]end}
ContextPtr={SetUpdate=function(_,f)update=f end,ClearUpdate=function()update=nil end}
stuck=false
P={IsTestPlayer=function(pid)return pid==0 end,Info=function(_,n)return {Index=n}end,
 HasBuilding=function(b,i)return b.present[i]==true end,
 CreateBuilding=function(q,i)if not stuck then q.present[i]=true end end,RemoveBuilding=function(b,i)b.present[i]=nil end}
function dispatch(pid,op,params)pending=function()GameEvents[params.OnStart].Fire(pid,params)end end
function click(group)pending=nil;api.Step(group);if pending then pending()end;for i=1,8 do if update then update(0.5)end end end
"""


class Probe(unittest.TestCase):
    def setUp(self):
        self.lua = LuaRuntime(unpack_returned_tuples=True)
        self.lua.execute(HARNESS)
        self.lua.execute((M / 'NetworkAmenityProbe.lua').read_text())
        self.lua.execute((M / 'UI/NetworkAmenityProbe_UI.lua').read_text())
        self.lua.execute("SPCNetworkAmenityProbe.Start(P);api=SPCNetworkAmenityProbeUI.New(P,function(s)shown=s end,dispatch)")

    def shown(self):
        return self.lua.globals().shown

    def test_cycle_reports_each_step_and_full_withdrawal(self):
        for count in (1, 2, 3):
            self.lua.execute('click()')
            self.assertIn('当前扣减：−%d' % count, self.shown())
            self.assertIn('本次应变化 -1，实测 -1：符合', self.shown())
            self.assertIn('其他城市：无变化', self.shown())
        for count in (2, 1, 0):
            self.lua.execute('click()')
            self.assertIn('当前扣减：' + ('−%d' % count if count else '0'), self.shown())
            self.assertIn('本次应变化 +1，实测 +1：符合', self.shown())
        self.lua.execute('assert(next(cities[1].present)==nil and next(cities[2].present)==nil and update==nil)')

    def test_b_reverse_subsets_reload_and_conflict(self):
        self.lua.execute("""
        click('B');assert(cities[1].present.BUILDING_SPC_AMENITY_TEST_RESEARCH)
        click();assert(not pending and shown:find('请先'))
        click('B');click('B');click('B')
        assert(logs[#logs].amenityMask==6)
        api.Stop();ExposedMembers={};api=SPCNetworkAmenityProbeUI.New(P,function(s)shown=s end,dispatch)
        Events.LoadScreenClose.Fire();click('B');assert(logs[#logs].amenityMask==4)
        click('B');assert(next(cities[1].present)==nil);click();assert(logs[#logs].amenityGroup=='A')
        """)

    def test_boundary_scope_and_unavailable_metrics(self):
        self.lua.execute("""
        Events.LocalPlayerTurnEnd.Fire();Events.PlayerTurnDeactivated.Fire(0);assert(#logs==0)
        click('B');local n=#logs
        Events.PlayerTurnDeactivated.Fire(1);GameEvents.PlayerTurnStarted.Fire(1);assert(#logs==n)
        Events.PlayerTurnDeactivated.Fire(0);assert(logs[#logs].point=='GP_END')
        Events.LocalPlayerTurnEnd.Fire();turn=11;GameEvents.PlayerTurnStarted.Fire(0)
        assert(logs[#logs].point=='GP_TURN');Events.LocalPlayerTurnBegin.Fire()
        local points={};for _,d in ipairs(logs) do if d.city==1 then
          assert(d.amenityGrowth==-15 and d.amenityYield=='NA');points[d.point]=true end end
        for _,k in ipairs({'BEFORE','GP_BEFORE','GP_STEP','STEP','GP_END','END','GP_TURN','TURN'})do assert(points[k],k)end
        n=#logs;cities[1].GetOwner=function()return 1 end;Events.PlayerTurnDeactivated.Fire(0);assert(#logs==n)
        api.Stop();assert(#Events.LocalPlayerTurnEnd.fns==0)
        """)

    def test_no_second_write_while_waiting(self):
        self.lua.execute("""
        api.StepB();local first=pending;api.Step();assert(first==pending);first();update(0.5);update(0.5)
        assert(logs[#logs].amenityGroup=='B' and logs[#logs].carrierCount==1)
        """)

    def test_shared_update_interrupt_does_not_replay_or_latch(self):
        self.lua.execute('''
        api.StepB();pending();assert(api.Busy())
        api.CancelWait();ContextPtr:ClearUpdate();assert(not api.Busy())
        api.Read();assert(logs[#logs].carrierCount==1)
        click('B');assert(logs[#logs].carrierCount==2)
        ''')

    def test_real_trace_retains_both_contexts(self):
        self.lua.execute('include=function()end;print=function()end')
        self.lua.execute((M / 'ExpeditionTrainingDiagnostics.lua').read_text())
        self.lua.execute('''
        GameEvents.SPC_NetworkAmenityProbe.fns={};api.Stop()
        SPCNetworkAmenityProbe.Start(P);api=SPCNetworkAmenityProbeUI.New(P,function(s)shown=s end,dispatch)
        click('B');local seen={}
        for _,r in ipairs(ExposedMembers.SPC_B205TrainingTrace.entries)do
         if r.point then seen[r.point]=r end
        end
        for _,k in ipairs({'GP_STEP','STEP'})do local r=seen[k]
         assert(r.amenityGroup=='B' and r.amenityEntertainment=='-1' and r.amenityGrowth=='-15')
         assert(r.amenityYield=='NA' and r.line:find('stage=NETWORK_AMENITY'))
        end
        ''')

    def test_delayed_effect_and_luxury_shift_are_shown_not_hidden(self):
        self.lua.execute('live=false;click()')
        self.assertIn('实测 +0：本回合未变', self.shown())
        self.lua.execute('live=true;turn=11;cities[1].luxury=3;cities[2].luxury=1;api.Read()')
        text = self.shown()
        self.assertIn('与上次读取对比：第10回合', text)
        self.assertIn('奢侈品 2 → 3', text)
        self.assertIn('B：宜居度 3 → 2（奢侈品 2 → 1）', text)

    def test_failed_write_is_reported(self):
        self.lua.execute('stuck=true;click()')
        self.assertIn('AMENITY_PROBE_READBACK', self.shown())

    def test_missing_reply_times_out(self):
        self.lua.execute('api.Step();for i=1,20 do if update then update(1)end end;assert(update==nil)')
        self.assertIn('没有收到回复', self.shown())

    def test_turn_and_load_only_log_while_active_and_never_write(self):
        self.lua.execute("""
        Events.LocalPlayerTurnBegin.Fire();assert(#logs==0)
        click();local n=#logs;local before=shown
        Events.LocalPlayerTurnBegin.Fire();assert(#logs>n and logs[#logs].point=='TURN' and shown==before)
        -- a fresh process after load still finds the carrier
        ExposedMembers={};api.Stop();api=SPCNetworkAmenityProbeUI.New(P,function(s)shown=s end,dispatch)
        Events.LoadScreenClose.Fire()
        local found;for _,d in ipairs(logs)do if d.point=='LOAD' and d.city==1 then found=d end end
        assert(found and found.carrierCount==1 and found.amenityTotal==4)
        for _,d in ipairs(logs)do for _,k in ipairs({'amenitySources','amenitySources2','amenitySources3'})do
         if d[k]then assert(#d[k]<=100 and not d[k]:find('[^%w_:%-%.|]'),d[k])end end end
        api.Stop();assert(#Events.LocalPlayerTurnBegin.fns==0 and #Events.LoadScreenClose.fns==0)
        """)


class Package(unittest.TestCase):
    def test_three_independent_minus_one_carriers(self):
        d = sqlite3.connect(':memory:')
        d.executescript("""CREATE TABLE Types(Type TEXT PRIMARY KEY,Kind);
        CREATE TABLE Buildings(BuildingType TEXT PRIMARY KEY,Name,Cost,PrereqDistrict,InternalOnly,CitizenSlots,Housing,Entertainment INTEGER DEFAULT 0);
        CREATE TABLE Modifiers(ModifierId TEXT PRIMARY KEY,ModifierType);
        CREATE TABLE ModifierArguments(ModifierId,Name,Value);CREATE TABLE BuildingModifiers(BuildingType,ModifierId);""")
        d.executescript((M / 'Data/NetworkReceptionCost.sql').read_text())
        rows = d.execute("""SELECT b.BuildingType,b.InternalOnly,m.ModifierType,a.Name,a.Value FROM Buildings b
         JOIN BuildingModifiers USING(BuildingType) JOIN Modifiers m USING(ModifierId) JOIN ModifierArguments a USING(ModifierId)""").fetchall()
        self.assertEqual({r[0] for r in rows}, {'BUILDING_SPC_NETWORK_COST_' + k for k in ('RESEARCH', 'CULTURE', 'INDUSTRY')})
        self.assertEqual({r[1:] for r in rows}, {(1, 'MODIFIER_SINGLE_CITY_ADJUST_ENTERTAINMENT', 'Amount', -1)})
        self.assertEqual(len(rows), 3)
        self.assertEqual(d.execute("SELECT count(*) FROM Buildings").fetchone(), (6,))
        self.assertEqual(d.execute("""SELECT count(*) FROM Buildings LEFT JOIN BuildingModifiers USING(BuildingType)
          WHERE BuildingType LIKE 'BUILDING_SPC_AMENITY_TEST_%' AND InternalOnly=1 AND Entertainment=-1
          AND ModifierId IS NULL""").fetchone(), (3,))

    def test_packaged_once_per_section(self):
        info = (M / 'SpecializationP0.modinfo').read_text()
        self.assertEqual(info.count('<File>NetworkAmenityProbe.lua</File>'), 2)
        self.assertEqual(info.count('<File>UI/NetworkAmenityProbe_UI.lua</File>'), 2)
        self.assertEqual(info.count('<File>Data/NetworkReceptionCost.sql</File>'), 2)
        logger = (M / 'ExpeditionTrainingDiagnostics.lua').read_text()
        for key in ('amenityTotal', 'amenityNeeded', 'amenityMood', 'amenitySources', 'amenitySources2', 'amenitySources3'):
            self.assertIn("'%s'" % key, logger)

    def test_panel_button_reaches_the_probe_and_a_broken_probe_spares_the_panel(self):
        from test_p0_panel_current_layout import panel_runtime
        _, lua = panel_runtime()
        lua.execute('''Controls.AmenityProbeButton.callbacks[Mouse.eLClick]();assert(#requests==0 and Controls.Status.text:find('未能启动'))
        Controls.CommerceREADButton.callbacks[Mouse.eLClick]();assert(#requests==1)''')


if __name__ == '__main__':
    unittest.main()
