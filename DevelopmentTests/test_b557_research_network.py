"""B557.584 D0069/D0072 Research Network and Infrastructure on the real Lua. LOCAL only."""
from pathlib import Path
import unittest
from lupa.lua55 import LuaRuntime

M = Path(__file__).resolve().parents[1]/'Mod'


def lua(*names):
    l = LuaRuntime(unpack_returned_tuples=True)
    l.globals().include = lambda name: None
    for n in names:
        l.execute((M/(n+'.lua')).read_text())
    return l


CAMPUS = """
function b(t,tier,extra)local r={type=t,name=t,ordinary=true,complete=true,pillaged=false,tier=tier,reason='INCLUDED'}
 for k,v in pairs(extra or {})do r[k]=v end;return r end
function facts(buildings,extra)local d={domain='DISTRICT_CAMPUS',id=7,type=1,plot=70,complete=true,pillaged=false,buildings=buildings}
 for k,v in pairs(extra or {})do d[k]=v end
 return {validity='VERIFIED',availability='READY',value={districts={d}}}end
targets={LIB=true,UNI=true,LAB=true,DATA=true,MAD=true}
full={b('LIB',1),b('UNI',2),b('LAB',3),b('DATA',4)}
"""


class ResearchGuidance(unittest.TestCase):
    def setUp(self):
        self.l = lua('ResearchChairModel')
        self.l.execute(CAMPUS + "G=SPCResearchChairModel")

    def test_full_campus_by_source_level(self):
        # Design table: L = I/II/III/IV -> +1/+3/+6/+10 on a complete T1-T4 Campus.
        for level, total in [(0, 0), (1, 1), (2, 3), (3, 6), (4, 10)]:
            self.assertEqual(self.l.eval(f'G.Plan({level},facts(full),targets).total'), total, level)

    def test_each_building_gets_its_own_tier_and_above_level_gets_nothing(self):
        self.l.execute("p=G.Plan(2,facts({b('LIB',1),b('MAD',1),b('UNI',2),b('LAB',3)}),targets)")
        self.assertEqual(self.l.eval('p.amounts.LIB'), 1)
        self.assertEqual(self.l.eval('p.amounts.MAD'), 1)  # same Tier counted separately
        self.assertEqual(self.l.eval('p.amounts.UNI'), 2)
        self.assertIsNone(self.l.eval('p.amounts.LAB'))
        self.assertEqual(self.l.eval('p.total'), 4)
        self.assertTrue(self.l.eval("(function()for _,r in ipairs(p.rows)do if r.type=='LAB' then return r.above end end end)()"))

    def test_ineligible_buildings_and_campus(self):
        self.assertEqual(self.l.eval("G.Plan(4,facts({b('LIB',1,{pillaged=true}),b('UNI',2,{complete=false}),b('LAB',3,{ordinary=false})}),targets).total"), 0)
        self.assertEqual(self.l.eval("G.Plan(4,facts(full,{pillaged=true}),targets).status"), 'NO_CAMPUS')
        self.assertEqual(self.l.eval("G.Plan(4,{validity='VERIFIED',availability='READY',value={districts={}}},targets).status"), 'NO_CAMPUS')
        self.assertEqual(self.l.eval('G.Plan(3,nil,targets).status'), 'NEEDS_BUILDINGS')

    def test_unknown_inputs_fail_instead_of_guessing(self):
        for expr, code in [('G.Plan(nil,facts(full),targets)', 'CHAIR_LEVEL_UNKNOWN'),
                           ('G.Plan(5,facts(full),targets)', 'CHAIR_LEVEL_UNKNOWN'),
                           ("G.Plan(2,facts({b('LIB',nil)}),targets)", 'CHAIR_TIER_OR_LOCATION_UNKNOWN'),
                           ("G.Plan(2,facts({b('NEW',1)}),targets)", 'CHAIR_TARGET_UNSUPPORTED'),
                           ("G.Plan(2,{validity='UNKNOWN'},targets)", 'CHAIR_BUILDINGS_UNKNOWN')]:
            with self.assertRaisesRegex(Exception, code):
                self.l.execute(expr)


class AcademicCollaboration(unittest.TestCase):
    def test_design_table_and_integer_floor(self):
        l = lua('ResearchExchange')
        for ds, points in [([1]*3, 1), ([3]*5, 7), ([6]*8, 24), ([10]*12, 60), ([], 0), ([0, 0], 0)]:
            l.globals().ds = l.table_from(ds)
            self.assertEqual(l.eval('(SPCResearchExchange.Points(ds))'), points, ds)
        for bad in ('{11}', '{1.5}', '{-1}', "{'x'}"):
            with self.assertRaisesRegex(Exception, 'EXCHANGE_DEPTH_UNKNOWN'):
                l.execute(f'SPCResearchExchange.Points({bad})')

    def test_carriers_are_binary_great_scientist_points(self):
        import sqlite3
        c = sqlite3.connect(':memory:')
        c.executescript('CREATE TABLE Types(Type,Kind);CREATE TABLE Buildings(BuildingType,Name,Cost,PrereqDistrict,InternalOnly,Housing,CitizenSlots);'
                        'CREATE TABLE Building_GreatPersonPoints(BuildingType,GreatPersonClassType,PointsPerTurn);')
        c.executescript((M/'Data/ResearchExchange.sql').read_text())
        rows = c.execute("select BuildingType,GreatPersonClassType,PointsPerTurn from Building_GreatPersonPoints order by PointsPerTurn").fetchall()
        self.assertEqual([r[2] for r in rows], [2**i for i in range(10)])
        self.assertEqual({r[1] for r in rows}, {'GREAT_PERSON_CLASS_SCIENTIST'})
        self.assertEqual(c.execute("select count(*) from Buildings where PrereqDistrict='DISTRICT_CAMPUS' and Housing=0 and CitizenSlots=0 and InternalOnly=1").fetchone()[0], 10)


class Infrastructure(unittest.TestCase):
    def test_four_plus_d_per_specialist(self):
        l = lua('ResearchInfrastructureShadow')
        l.execute("""S=SPCResearchInfrastructureShadow
        function plan(D,workers)
         return S.Plan({validity='VERIFIED',identity='RESEARCH',active=4,workers=workers},
          {validity='VERIFIED',availability='READY',value={domains={DISTRICT_CAMPUS={value=D,districtID=7}}}})end""")
        # Design table (HD standard Campus, specialists full): D0/1 -> 4, D1/2 -> 10, D3/3 -> 21, D6/4 -> 40.
        for D, s, science in [(0, 1, 4), (1, 2, 10), (3, 3, 21), (6, 4, 40), (10, 4, 56), (6, 0, 0)]:
            self.assertEqual(l.eval(f'plan({D},{s}).science'), science, (D, s))

    def test_runtime_coefficient_fits_four_bits(self):
        text = (M/'ResearchInfrastructure.lua').read_text()
        self.assertIn('local amount=p.workers>0 and M.Base+p.d or 0', text)
        self.assertIn('M.Base=4', text)
        self.assertLess(4 + 10, 2**4)


class Bridge(unittest.TestCase):
    def fixture(self):
        from test_culture_network import fixture
        l = fixture()
        # City 4 is a Research source (ACTIVE III) routed to hub 2, which distributes to 1 and 5.
        l.execute("cities[4].kind='RESEARCH';cities[4].potential=4;cities[4].active=3;send('0,4,0,2,10;0,2,0,1,11;0,2,0,5,12',3)")
        return l

    def test_research_batch_recipients_and_levels(self):
        l = self.fixture()
        l.execute("""b=net.CurrentResearchBatch(0)
        function from(cid)local t={};for src in pairs(b.recipients[cid] or {})do t[#t+1]=src end;table.sort(t);return table.concat(t,',')end""")
        self.assertEqual(l.eval('from(2)'), '4')       # hub receives its direct source
        self.assertEqual(l.eval('from(5)'), '4')       # distribution receiver
        self.assertEqual(l.eval('from(1)'), '1,4')     # capital Research self-access plus distribution
        self.assertEqual(l.eval('from(3)'), '')
        self.assertEqual(l.eval('b.levels[4]'), 3)
        self.assertEqual(l.eval('b.levels[1]'), 3)
        self.assertIsNone(l.eval('b.levels[2]'))       # Commerce is not a Research level
        self.assertEqual(l.eval('b.input.effectAvailability'), 'AVAILABLE')

    def test_batch_is_a_copy(self):
        l = self.fixture()
        l.execute("local b=net.CurrentResearchBatch(0);b.recipients[5]=nil;b.levels[4]=0")
        self.assertEqual(l.eval('net.CurrentResearchBatch(0).levels[4]'), 3)
        self.assertTrue(l.eval('net.CurrentResearchBatch(0).recipients[5][4]'))

    def test_route_removal_drops_reception(self):
        l = self.fixture()
        l.execute("send('0,2,0,1,11;0,2,0,5,12',2)")
        self.assertIsNone(l.eval('net.CurrentResearchBatch(0).recipients[5]'))

    def test_unavailable_network_raises_for_hold(self):
        from test_culture_network import fixture
        l = fixture(False)
        with self.assertRaises(Exception):
            l.execute('net.CurrentResearchBatch(0)')


class GuidanceDependents(unittest.TestCase):
    """A source city's ACTIVE change re-audits the cities receiving it, not the whole player."""
    def fixture(self):
        from test_refactor_s5d1 import research
        l = research()
        # City 2 receives only city 1's Research network (city 2 is not a source itself).
        l.execute("""shared.NetworkBridge.CurrentResearchBatch=function(pid)
          return {input={validity='VERIFIED',effectAvailability='AVAILABLE'},recipients={[1]={[1]=true},[2]={[1]=true}},
           levels={[1]=cities[1].active},rolesPending={}}end
          cities[2].active=1;chair.Audit()""")
        return l

    def test_source_level_change_reaches_receiver(self):
        l = self.fixture()
        self.assertEqual(l.eval("cc('BUILDING_UNIVERSITY',cities[2])"), 2)
        l.execute("cities[1].active=1;chair.Audit({player=0,city=1})")
        self.assertEqual(l.eval("cc('BUILDING_UNIVERSITY',cities[2])"), 0)
        self.assertEqual(l.eval("cc('BUILDING_LIBRARY',cities[2])"), 1)
        self.assertFalse(l.eval("chair.errors[0][2]"))

    def test_withdrawn_source_still_reaches_previous_receiver(self):
        l = self.fixture()
        # City 1 stops being a source: the new view drops the edge, the applied record keeps it.
        l.execute("""shared.NetworkBridge.CurrentResearchBatch=function(pid)
          return {input={validity='VERIFIED',effectAvailability='AVAILABLE'},recipients={},levels={},rolesPending={}}end
          chair.Audit({player=0,city=1})""")
        self.assertEqual(l.eval("cc('BUILDING_LIBRARY',cities[2])"), 0)

    def test_receiver_scope_does_not_widen(self):
        l = self.fixture()
        l.execute("cities[1].GetBuildings=function()error('SOURCE_READ_FROM_RECEIVER_SCOPE')end;chair.Audit({player=0,city=2})")
        self.assertFalse(l.eval("chair.errors[0][2]"))


if __name__ == '__main__':
    unittest.main()
