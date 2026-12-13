"""B567 Applied Research Gold encoding range (Advisor C0).

Commercial Hub and Harbor each give 3*K*D Gold per specialist and are summed
before the floor; with K=1 and the shared D cap 10 the coefficient reaches 60.
The real SQL and the actual writer must encode every value in that range and
still reject values outside the carrier encoding instead of clamping them.
"""
import sqlite3
import unittest
from pathlib import Path

from test_refactor_s5d1 import research

ROOT = Path(__file__).resolve().parents[1]
SQL = ROOT / 'Mod/Data/ResearchApply.sql'


def runtime():
    l = research()
    l.execute("""
    ap=shared.ResearchApply
    local native=svc.Read
    local function deep(pid,c,t)
     local v=native(pid,c,t)
     for _,m in ipairs(SPCResearchApplyModel.Mapping)do v.value.domains[m[1]]={value=0,districtID=20}end
     v.value.domains.DISTRICT_COMMERCIAL_HUB={value=D1,districtID=20}
     v.value.domains.DISTRICT_HARBOR={value=D2,districtID=21}
     return v
    end
    svc.Read=deep;shared.DistrictCompleteness.ReadFacts=deep
    function coefficient(c,y)
     local n=0
     for i=0,SPCResearchApply.Bits[y]-1 do
      if c.carriers[GameInfo.Buildings['BUILDING_SPC_RESEARCH_APPLY_'..y..'_'..i].Index]then n=n+2^i end
     end
     return n
    end
    """)
    return l


class GoldRange(unittest.TestCase):
    def test_real_sql_has_gold_weight_32_and_five_bits_elsewhere(self):
        db = sqlite3.connect(':memory:')
        db.executescript('CREATE TABLE Types(Type,Kind);'
                         'CREATE TABLE Buildings(BuildingType,Name,Cost,PrereqDistrict,InternalOnly,CitizenSlots,Housing);'
                         'CREATE TABLE Building_CitizenYieldChanges(BuildingType,YieldType,YieldChange);')
        db.executescript(SQL.read_text())
        weights = {}
        for building, yield_type, change in db.execute('SELECT * FROM Building_CitizenYieldChanges'):
            self.assertEqual(building.rsplit('_', 1)[0], 'BUILDING_SPC_RESEARCH_APPLY_' + yield_type[6:])
            self.assertEqual(change, 2 ** int(building.rsplit('_', 1)[1]))
            weights.setdefault(yield_type, []).append(change)
        self.assertEqual(sorted(weights['YIELD_GOLD']), [1, 2, 4, 8, 16, 32])
        for y in ('YIELD_FOOD', 'YIELD_PRODUCTION', 'YIELD_CULTURE', 'YIELD_FAITH'):
            self.assertEqual(sorted(weights[y]), [1, 2, 4, 8, 16])
        db.close()

    def test_writer_encodes_combined_depths_up_to_the_cap(self):
        l = runtime()
        for d1, d2 in ((5, 5), (5, 6), (6, 6), (10, 10), (0, 10), (10, 0)):
            l.execute(f"D1={d1};D2={d2};ap.Audit({{player=0,city=1}})")
            self.assertIsNone(l.eval('ap.errors[0] and ap.errors[0][1]'), (d1, d2))
            self.assertEqual(l.eval("coefficient(cities[1],'GOLD')"), 3 * (d1 + d2), (d1, d2))
        # Lowering removes only the bits no longer wanted; a repeat audit writes nothing.
        l.execute("D1=1;D2=0;ap.Audit({player=0,city=1})")
        self.assertEqual(l.eval("coefficient(cities[1],'GOLD')"), 3)
        l.execute("local w=writes;ap.Audit({player=0,city=1});assert(writes==w)")

    def test_out_of_encoding_value_is_rejected_not_clamped(self):
        l = runtime()
        l.execute("D1=10;D2=10;ap.Audit({player=0,city=1})")
        # 3*(11+11)=66 exceeds the 6-bit Gold encoding; the shared D cap keeps
        # real input at 10, so this only proves the guard.
        l.execute("D1=11;D2=11;w=writes;ap.Audit({player=0,city=1})")
        self.assertIn('AP_ENCODING_RANGE', str(l.eval('ap.errors[0][1]')))
        self.assertEqual(l.eval('writes==w'), True)
        self.assertEqual(l.eval("coefficient(cities[1],'GOLD')"), 60)


if __name__ == '__main__':
    unittest.main()
