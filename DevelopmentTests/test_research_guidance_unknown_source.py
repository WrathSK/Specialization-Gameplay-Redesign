"""B571 (audit C4): an UNKNOWN Research source level never becomes a confirmed zero.

Real NetworkBridge + NetworkInput + ResearchChair carrier writer in one runtime.
Topology: source 4 -> hub 2 -> receivers 1 and 5; capital 1 (Research) -> 3.
City 3 receives only city 1, so it is the unrelated receiver. LOCAL only.
"""
import unittest
from test_culture_network import fixture

ROUTES = "'0,4,0,2,10;0,2,0,1,11;0,2,0,5,12;0,1,0,3,13',4"
CHAIR = r"""
shared.CityProgressionStore.Base=function(pid,c)return {owner=pid,cityID=c.id,specialization=c.kind,potential=c.potential}end
local targets={{BuildingType='BUILDING_LIBRARY'},{BuildingType='BUILDING_UNIVERSITY'},{BuildingType='BUILDING_RESEARCH_LAB'}}
local rows0=P.Rows;P.Rows=function(t)if t=='SPC_ResearchChairTargets'then return targets end;return rows0(t)end
local info0=P.Info;P.Info=function(t,id)
 if type(id)=='string' and id:match('^BUILDING_SPC_RESEARCH_CHAIR_')then return {Index=id,BuildingType=id,PrereqDistrict='DISTRICT_CAMPUS',CitizenSlots=0,Housing=0}end
 return info0(t,id)end
local tiers={BUILDING_LIBRARY=1,BUILDING_UNIVERSITY=2,BUILDING_RESEARCH_LAB=4}
local function campus(c)local bs={}
 for t,tier in pairs(tiers)do bs[#bs+1]={type=t,name=t,tier=tier,ordinary=true,complete=true,pillaged=false}end
 return {validity='VERIFIED',availability='READY',value={districts={{domain='DISTRICT_CAMPUS',complete=not c.noCampus,pillaged=false,plot=c.id*100,buildings=bs}}}}end
shared.DistrictCompleteness={ReadFacts=function(pid,c)return campus(c)end,Read=function(pid,c)return campus(c)end}
include('ResearchChairModel');include('ResearchChair')
SPCResearchChair.Start(P,shared);chair=shared.ResearchChair;chair.ready=true
function guide(c)local n=0;for t in pairs(tiers)do for bit=0,7 do
 if c.present['BUILDING_SPC_RESEARCH_CHAIR_'..t..'_'..bit] and not c.damage['BUILDING_SPC_RESEARCH_CHAIR_'..t..'_'..bit] then n=n+2^bit end end end;return n end
-- Save-restored carriers: Library +1 and University +2 at the Campus plot.
function restore(c)for _,id in ipairs({'BUILDING_SPC_RESEARCH_CHAIR_BUILDING_LIBRARY_0','BUILDING_SPC_RESEARCH_CHAIR_BUILDING_UNIVERSITY_1'})do
 c.present[id]=true;c.locations[id]=c.id*100;c.damage[id]=false end end
function err(id)return chair.errors[0] and chair.errors[0][id] or false end
"""


def runtime(source_readable):
    l = fixture(False)
    l.execute("cities[4].kind='RESEARCH';cities[4].potential=4;cities[4].active=3")
    l.execute(CHAIR)
    if not source_readable:
        # Cold load: the Store base keeps identity and potential, ACTIVE is unreadable, no prior row.
        l.execute("cities[4].fail=true;for _,id in ipairs({1,2,3,5})do restore(cities[id])end")
    l.execute(f"send({ROUTES});fire('LoadScreenClose');chair.Audit()")
    return l


class ColdUnknownSource(unittest.TestCase):
    def test_bridge_marks_the_unknown_level(self):
        l = runtime(False)
        self.assertEqual(l.eval("net.Input(0).provenance[4].status"), 'UNKNOWN')
        self.assertEqual(l.eval("net.Input(0).effectAvailability"), 'AVAILABLE')
        self.assertEqual(l.eval("net.CurrentResearchBatch(0).levels[4]"), 0)
        self.assertTrue(l.eval("net.CurrentResearchBatch(0).levelUnknown[4]"))
        self.assertIsNone(l.eval("net.CurrentResearchBatch(0).levelUnknown[1]"))

    def test_receivers_of_the_unknown_source_keep_restored_carriers(self):
        l = runtime(False)
        for cid in (2, 5, 1):
            self.assertEqual(l.eval(f"guide(cities[{cid}])"), 3, cid)
            self.assertIn('CHAIR_SOURCE_LEVEL_UNKNOWN', l.eval(f"tostring(err({cid}))"), cid)
        self.assertIn('来源启用等级暂不可读', l.eval("chair.Describe(0,cities[5])"))

    def test_unrelated_receiver_still_updates(self):
        l = runtime(False)
        # City 3 receives only capital 1 (ACTIVE 3): Library 1 + University 2.
        self.assertEqual(l.eval("guide(cities[3])"), 3)
        self.assertFalse(l.eval("err(3)"))
        l.execute(f"cities[1].active=1;send({ROUTES});chair.Audit()")
        self.assertEqual(l.eval("guide(cities[3])"), 1)
        self.assertEqual(l.eval("guide(cities[5])"), 3)

    def test_recovery_reconciles_to_the_read_level(self):
        l = runtime(False)
        l.execute(f"cities[4].fail=false;cities[4].active=1;send({ROUTES});chair.Audit()")
        self.assertEqual(l.eval("guide(cities[5])"), 1)
        self.assertFalse(l.eval("err(5)"))

    def test_confirmed_route_exit_removes_despite_unknown_level(self):
        l = runtime(False)
        # Source 4 no longer reaches hub 2: receiver 5 has no Research source at all.
        l.execute("send('0,2,0,1,11;0,2,0,5,12;0,1,0,3,13',3);chair.Audit()")
        self.assertEqual(l.eval("guide(cities[5])"), 0)
        self.assertFalse(l.eval("err(5)"))

    def test_confirmed_campus_loss_still_removes(self):
        l = runtime(False)
        l.execute("cities[5].noCampus=true;chair.Audit()")
        self.assertEqual(l.eval("guide(cities[5])"), 0)


class ReadableSource(unittest.TestCase):
    def test_confirmed_zero_removes(self):
        l = runtime(True)
        self.assertEqual(l.eval("guide(cities[5])"), 3)
        l.execute(f"cities[4].active=0;send({ROUTES});chair.Audit()")
        self.assertEqual(l.eval("guide(cities[5])"), 0)
        self.assertFalse(l.eval("err(5)"))

    def test_in_session_retained_level_keeps_its_contribution(self):
        l = runtime(True)
        l.execute(f"cities[4].fail=true;send({ROUTES});chair.Audit()")
        self.assertEqual(l.eval("net.Input(0).provenance[4].status"), 'RETAINED')
        self.assertIsNone(l.eval("net.CurrentResearchBatch(0).levelUnknown[4]"))
        self.assertEqual(l.eval("guide(cities[5])"), 3)
        self.assertFalse(l.eval("err(5)"))


if __name__ == '__main__':
    unittest.main()
