"""B570 (B566 audit C1): while route topology is pending, Commercialization keeps
the last applied Gold and lets only confirmed reductions withdraw their share
(Commerce.md, Network.md "未确认不等于失效"). A withheld increase must never be
published as operating Gold nor become the baseline for a later write.
Actual Commerce, bridge and carrier writer (refactor_defect_fixtures.commerce)."""
import unittest
from refactor_defect_fixtures import commerce

SETUP = """
assert(toggle(2,'DISTRICT_CAMPUS',true))
era=2;Players[0].GetEra=function()return era end
cities[1].yields.SCIENCE=20;com.SourceChanged(0,1)
function shown()return com.views['0:2'].totalGold end
function paid()return ownedGold(cities[2])end
assert(paid()==21 and shown()==21 and com.views['0:2'].stage=='READY')
"""


class HeldIncrease(unittest.TestCase):
    def run_lua(self, body):
        commerce().execute(SETUP + body)

    def test_era_rise_while_pending_is_withheld_and_not_shown(self):
        self.run_lua("""
net.CheckEvidence(false);assert(paid()==21 and shown()==21)
era=3;com.SourceChanged(0,2)
assert(paid()==21 and shown()==21,'withheld era increase published: '..tostring(shown()))
assert(com.views['0:2'].stage=='RETAINED' and com.views['0:2'].era==3)
""")

    def test_confirmed_reduction_after_withheld_increase_never_raises_gold(self):
        self.run_lua("""
net.CheckEvidence(false);era=3;com.SourceChanged(0,2)
cities[2].depths.DISTRICT_CAMPUS=1;com.SourceChanged(0,2)
-- Last reliable era E=3 with the confirmed depth 1: 15 + .05*1*X.
assert(paid()==17 and shown()==17,'pending reduction raised Gold: paid '..paid()..' shown '..tostring(shown()))
""")

    def test_route_proof_reconciles_the_withheld_increase(self):
        self.run_lua("""
net.CheckEvidence(false);era=3;com.SourceChanged(0,2)
cities[2].depths.DISTRICT_CAMPUS=1;com.SourceChanged(0,2);assert(paid()==17)
send('0,4,0,2,10;0,2,0,1,11;0,2,0,5,12',3) -- the same routes, now proven
assert(paid()==22 and shown()==22 and com.views['0:2'].stage=='READY' and com.views['0:2'].era==4)
""")


if __name__ == '__main__':
    unittest.main()
