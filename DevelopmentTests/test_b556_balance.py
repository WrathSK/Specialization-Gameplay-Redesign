"""B556.583 D0069/D0070/D0072 balance formulas on the real Lua models. LOCAL only."""
from pathlib import Path
import unittest
from lupa.lua55 import LuaRuntime

M = Path(__file__).resolve().parents[1]/'Mod'


def lua(*names):
    l = LuaRuntime(unpack_returned_tuples=True)
    for n in names:
        l.execute((M/(n+'.lua')).read_text())
    return l


class Commercialization(unittest.TestCase):
    def setUp(self):
        self.l = lua('CommerceCalculation')
        self.l.execute("""
        C=SPCCommerceCalculation
        function one(D,X,R,E)
         local rows=C.Layout({'DISTRICT_CAMPUS'},1,3,{DISTRICT_CAMPUS=D})
         return C.Finish(rows,{DISTRICT_CAMPUS={X=X,city=7}},R,E)
        end""")

    def test_era_base_inside_floor_and_reputation(self):
        # (5E + 0.05DX)(1+0.005R), floored per domain.
        for D, X, R, E, gold in [(0, 0, 0, 1, 5), (3, 20, 0, 3, 18), (3, 20, 40, 3, 21),
                                 (10, 37, 0, 1, 23), (1, 1, 0, 8, 40), (2, 15, 20, 2, 12)]:
            got = self.l.eval(f'one({D},{X},{R},{E}).totalGold')
            self.assertEqual(got, gold, (D, X, R, E))

    def test_each_enabled_domain_gets_its_own_era_base(self):
        got = self.l.eval("""C.Finish(C.Layout({'DISTRICT_CAMPUS','DISTRICT_THEATER','DISTRICT_HOLY_SITE'},3,3,
          {DISTRICT_CAMPUS=0,DISTRICT_THEATER=0,DISTRICT_HOLY_SITE=0}),
          {DISTRICT_CAMPUS={X=0,city=1},DISTRICT_THEATER={X=0,city=1},DISTRICT_HOLY_SITE={X=0,city=1}},0,3).totalGold""")
        self.assertEqual(got, 45)  # Medieval, three domains: 3 x 5 x 3

    def test_era_is_required(self):
        with self.assertRaisesRegex(Exception, 'COMMERCE_ERA_UNKNOWN'):
            self.l.execute('one(1,1,0,nil)')
        with self.assertRaisesRegex(Exception, 'COMMERCE_ERA_UNKNOWN'):
            self.l.execute('one(1,1,0,1.5)')


class AppliedResearch(unittest.TestCase):
    def test_k_is_one(self):
        l = lua('ResearchApplyModel')
        self.assertEqual(l.eval('SPCResearchApplyModel.K'), 1.0)
        l.execute("""
        local f={validity='VERIFIED',identity='RESEARCH',active=3,potential=3}
        local depth={validity='VERIFIED',availability='READY',value={domains={DISTRICT_CAMPUS={value=1},
         DISTRICT_INDUSTRIAL_ZONE={value=1},DISTRICT_COMMERCIAL_HUB={value=3}}}}
        p=SPCResearchApplyModel.Plan(f,depth,2)""")
        # D1 already produces: Production 1, Gold 3 x 3 = 9 per specialist.
        self.assertEqual(l.eval('p.per.PRODUCTION'), 1)
        self.assertEqual(l.eval('p.per.GOLD'), 9)
        self.assertEqual(l.eval('p.total.GOLD'), 18)


class CapitalRate(unittest.TestCase):
    def test_base_profit_rate_table(self):
        from test_pu06c_capital_terms import capital
        v = capital()
        v.execute("assert(openQuote());q=first().quote")
        D, S, C, r = (v.eval('q.' + k) for k in 'DSCr')
        self.assertAlmostEqual(r, (.25 + .01*D*S)*C, places=12)
        # Owner D0070 table, C = 1.25: D x S = 1/3/9/24/40 -> 32.50/35.00/42.50/61.25/81.25%.
        for D, S, pct in [(1, 1, 32.5), (1, 3, 35.0), (3, 3, 42.5), (6, 4, 61.25), (10, 4, 81.25)]:
            self.assertAlmostEqual((.25 + .01*D*S)*1.25*100, pct)


class Housing(unittest.TestCase):
    def test_per_building_count(self):
        l = LuaRuntime(unpack_returned_tuples=True)
        l.globals().include = lambda name: None
        l.execute((M/'Lv2Housing.lua').read_text())
        l.execute("""
        H=SPCLv2Housing
        function b(tier,extra)local r={type='B'..tier,ordinary=true,complete=true,pillaged=false,tier=tier,reason='INCLUDED'}
         for k,v in pairs(extra or {})do r[k]=v end;return r end
        function n(list)local w=H.Wanted(list);local c=0;for i=0,H.Carriers-1 do if w[i]then c=c+1 end end;return c end""")
        cases = {
            '{}': 1,
            '{b(1)}': 2,
            '{b(1),b(1),b(2)}': 4,  # same-Tier buildings each count (D0069)
            "{b(1),b(2,{pillaged=true}),b(3,{complete=false}),b(4,{ordinary=false})}": 2,
            "{b(0,{reason='ORDINARY_TIER_ZERO'}),b(2)}": 2,
        }
        for expr, want in cases.items():
            self.assertEqual(l.eval(f'n({expr})'), want, expr)
        with self.assertRaisesRegex(Exception, 'B2_HOUSING_ENCODING_RANGE'):
            l.execute('local t={};for i=1,16 do t[i]=b(1)end;H.Wanted(t)')

    def test_sixteen_unit_carriers(self):
        import sqlite3
        c = sqlite3.connect(':memory:')
        c.executescript('CREATE TABLE Types(Type,Kind);CREATE TABLE Buildings(BuildingType,Name,Cost,PrereqDistrict,InternalOnly,Housing,CitizenSlots);'
                        'CREATE TABLE SPC_Lv2HousingTiers(BuildingType,DistrictType,Tier);')
        sql = (M/'Data/Lv2Housing.sql').read_text()
        sql = '\n'.join(x for x in sql.splitlines() if 'SPC_Lv2HousingTiers' not in x)
        c.executescript(sql)
        self.assertEqual(c.execute("select count(*),sum(Housing) from Buildings where BuildingType like 'BUILDING_SPC_DEV_LV2_HOUSING_%'").fetchone(), (16, 16))


if __name__ == '__main__':
    unittest.main()
