"""B566 management capacity (D0067 + D0073) with the actual module, EffectiveFacts
ACTIVE rule and Gameplay request wiring. LOCAL only; native timing is
USER_GAME_TEST_REQUIRED."""
from pathlib import Path
import unittest

from lupa.lua51 import LuaRuntime

ROOT = Path(__file__).resolve().parents[1]
M = ROOT / 'Mod'

HARNESS = """
local function event()local e={fns={}};function e.Add(fn)e.fns[#e.fns+1]=fn end
 function e.Fire(...)for _,f in ipairs(e.fns)do f(...)end end;return e end
Events={GovernorPointsChanged=event()}
turn=60;props={};points=10;writes=0
Game={GetCurrentGameTurn=function()return turn end,GetProperty=function(self,k)return props[k]end}
local function city(id)return {GetID=function()return id end,GetOwner=function(self)return self.owner end,owner=0,
 GetName=function()return 'LOC_CITY_NAME_'..id end}end
cities={[1]=city(1),[2]=city(2),[3]=city(3)}
Players={[0]={GetGovernors=function()return {GetGovernorPoints=function()return points end}end,
 GetCities=function()return {FindID=function(_,id)return cities[id]end,
  Members=function()local ids={};for id in pairs(cities)do ids[#ids+1]=id end;table.sort(ids)
   local i=0;return function()i=i+1;local id=ids[i];if id then return i,cities[id]end end end}end}}
local function copy(v)if type(v)~='table'then return v end;local r={};for k,x in pairs(v)do r[k]=copy(x)end;return r end
P={Field=function(t,k)return t and t[k]end,IsTestPlayer=function(pid)return pid==0 end,
 SetProperty=function(obj,k,v)writes=writes+1;props[k]=copy(v)end}
invalidations=0;emitted={};listened={}
shared={EffectiveFacts={Invalidate=function()invalidations=invalidations+1 end,
  Read=function(pid,c)return {specialization=c:GetID()==3 and 'NONE' or 'RESEARCH',potential=4,active=0}end},
 NativeFacts={Capacity=function(pid,ids)local t={};for _,id in ipairs(ids)do t[#t+1]=id end;table.sort(t);emitted[#emitted+1]=table.concat(t,',')end}}
"""


def runtime():
    lua = LuaRuntime()
    lua.execute(HARNESS)
    lua.execute((M / 'ManagementCapacity.lua').read_text())
    lua.execute("""
    C=SPCManagementCapacity.Start(P,shared)
    function eff(id)return C.Effective(0,cities[id])end
    function set(t)return pcall(C.Set,0,t)end
    function nextTurn()turn=turn+1;C.Tick(0)end
    function row(id)return props[SPCManagementCapacity.KEY..'0'].cities[tostring(id)]end
    """)
    return lua


class Rules(unittest.TestCase):
    def setUp(self):
        self.lua = LuaRuntime()
        self.lua.execute((M / 'ManagementCapacity.lua').read_text())

    def test_design_arrival_table(self):
        # Shared.md: 4 points at T60 arrive 0,1,2,3,4 over T60..T64.
        self.lua.execute("""
        local K=SPCManagementCapacity;local e=K.Assign(K.Empty(7),4);local seen={e.effective}
        for _=1,4 do e=K.Advance(e);seen[#seen+1]=e.effective end
        assert(table.concat(seen,',')=='0,1,2,3,4' and e.allocated==4 and e.residual==0)
        """)

    def test_design_residual_table(self):
        # D0073: withdraw all 4 at T60, re-allocate 4 at T60/T61/T62/T64.
        self.lua.execute("""
        local K=SPCManagementCapacity
        local full={cityID=7,allocated=4,effective=4,residual=0}
        local function after(waits)
         local e=K.Assign(full,0);assert(e.effective==0 and e.residual==4 and e.allocated==0)
         for _=1,waits do e=K.Advance(e)end
         e=K.Assign(e,4);local seen={e.effective}
         while e.effective<4 do e=K.Advance(e);seen[#seen+1]=e.effective end
         return table.concat(seen,',')
        end
        assert(after(0)=='4');assert(after(1)=='3,4');assert(after(2)=='2,3,4');assert(after(4)=='0,1,2,3,4')
        """)

    def test_partial_withdrawal_and_unarrived_points(self):
        self.lua.execute("""
        local K=SPCManagementCapacity
        local e=K.Assign({cityID=1,allocated=4,effective=2,residual=0},1)
        assert(e.effective==1 and e.residual==1) -- only arrived points become residual
        e=K.Assign({cityID=1,allocated=4,effective=2,residual=0},2);assert(e.effective==2 and e.residual==0)
        e=K.Assign({cityID=1,allocated=1,effective=1,residual=4},4);assert(e.effective==4 and e.residual==1)
        e=K.Assign({cityID=1,allocated=0,effective=0,residual=4},4);e=K.Assign(e,4);assert(e.effective==4)
        e=K.Assign({cityID=1,allocated=4,effective=4,residual=3},0);assert(e.residual==4,'residual is capped at 4')
        assert(not pcall(K.Assign,{cityID=1,allocated=0,effective=0,residual=0},5))
        """)

    def test_request_parse_is_strict(self):
        self.lua.execute("""
        local K=SPCManagementCapacity;local t=K.Parse('458757:4;3:0');assert(t[458757]==4 and t[3]==0)
        for _,bad in ipairs({'','1:5','1:-1','a:1','1:1;1:2','1:1;','1:1:1',' 1:1'})do
         assert(not pcall(K.Parse,bad),bad)
        end
        """)


class Runtime(unittest.TestCase):
    def test_set_tick_and_active_notifications(self):
        lua = runtime()
        lua.execute("""
        assert(eff(1)==0 and writes==0 and shared.CapacitySummary==nil)
        assert(set({[1]=4,[2]=2}));assert(eff(1)==0 and eff(2)==0 and writes==1)
        assert(#emitted==0,'no arrived change, no ACTIVE emission')
        assert(shared.CapacitySummary.used==6 and shared.CapacitySummary.total==10)
        C.Tick(0);assert(writes==1,'same turn is a no-op')
        nextTurn();assert(eff(1)==1 and eff(2)==1 and emitted[1]=='1,2' and invalidations==1)
        nextTurn();nextTurn();nextTurn();assert(eff(1)==4 and eff(2)==2)
        -- Withdrawal is immediate and lowers ACTIVE in the same turn.
        assert(set({[1]=1}));assert(eff(1)==1 and emitted[#emitted]=='1' and row(1).residual==3)
        assert(set({[1]=4}));assert(eff(1)==4 and row(1).residual==0,'same-turn return restores at once')
        """)

    def test_pool_city_and_whole_draft_rejections(self):
        lua = runtime()
        lua.execute("""
        assert(set({[1]=4,[2]=4}))
        local ok,err=set({[3]=3});assert(not ok and err:find('CAPACITY_POOL_EXCEEDED'))
        ok,err=set({[3]=2,[9]=1});assert(not ok and err:find('CAPACITY_CITY_NOT_OWNED'))
        assert(row(3)==nil and writes==1,'a rejected draft changes nothing')
        assert(set({[1]=2,[3]=4}),'one draft may move points between cities')
        assert(row(1).allocated==2 and row(3).allocated==4)
        points=12;Events.GovernorPointsChanged.Fire(0);assert(shared.CapacitySummary.total==12)
        """)

    def test_loss_releases_and_recapture_starts_from_zero(self):
        lua = runtime()
        lua.execute("""
        assert(set({[1]=4,[2]=4}));for _=1,4 do nextTurn()end;assert(eff(1)==4)
        cities[1].owner=5;cities[1]=nil -- conquered: the old city ID leaves the player
        nextTurn();assert(row(1)==nil,'the lost entry is dropped at the next write')
        assert(shared.CapacitySummary.used==4 and set({[2]=4,[3]=2}),'released points are free again')
        cities[7]={GetID=function()return 7 end,GetOwner=function()return 0 end,GetName=function()return 'X'end}
        assert(eff(7)==0,'a recaptured city has a new ID and no allocation or residual')
        """)

    def test_catch_up_after_unseen_turns_and_view(self):
        lua = runtime()
        lua.execute("""
        assert(set({[1]=3}));turn=62;C.Tick(0);assert(eff(1)==2,'a save made before activation catches up')
        turn=90;C.Tick(0);assert(eff(1)==3)
        local v=C.View(0);assert(v.total==10 and v.used==3 and #v.cities==3)
        assert(v.cities[1].allocated==3 and v.cities[1].effective==3 and v.cities[1].specialization=='RESEARCH')
        assert(v.cities[3].specialization=='NONE' and v.cities[3].allocated==0 and v.cities[3].name=='LOC_CITY_NAME_3')
        props[SPCManagementCapacity.KEY..'0'].cities['1'].effective=4
        assert(not pcall(eff,1),'an invalid saved ledger fails fast')
        """)


class Wiring(unittest.TestCase):
    def test_active_rule_requests_and_packaging(self):
        facts = (M / 'EffectiveFacts.lua').read_text()
        self.assertIn('math.min(out.potential,shared.ManagementCapacity.Effective(pid,city))', facts)
        self.assertNotIn('Governor', facts)
        gameplay = (M / 'Gameplay.lua').read_text()
        self.assertIn('params.Action=="CAPACITY_READ" or params.Action=="CAPACITY_SET"', gameplay)
        self.assertIn("composition.Run('ManagementCapacity',{'EffectiveFacts','NativeFacts'}", gameplay)
        self.assertNotIn('"GOVERNOR"', gameplay)
        store = (M / 'CityProgressionStore.lua').read_text()
        self.assertIn('pcall(capacity.Tick,pid)', store)
        modinfo = (M / 'SpecializationP0.modinfo').read_text()
        self.assertEqual(modinfo.count('<File>ManagementCapacity.lua</File>'), 2)
        self.assertNotIn('GovernorProbe', modinfo)
        self.assertFalse((M / 'Data' / 'GovernorProbe.sql').exists())
        self.assertNotIn('GovernorGate', (M / 'Probe.lua').read_text())
        for name in ['EngineeringStudyProjects', 'ResearchManuscriptProjects', 'DialogueProjects', 'CrewProjects',
                     'LevelBannerState', 'Restructuring', 'UI/CityPotential', 'UI/UnitPanelActions',
                     'UI/CrewProjectOrder', 'UI/DialogueRefresh']:
            self.assertNotRegex((M / (name + '.lua')).read_text(), r"'Governor(Assigned|Established|Promoted|Changed)'", name)


if __name__ == '__main__':
    unittest.main()
