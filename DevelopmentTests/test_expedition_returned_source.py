"""B574 (B566 audit C6): a returned Culture IV city the Store has proved keeps
one source identity across training eligibility, reservation, exact lookup,
creation and birth, even when the native binding property is gone.

Real Store, Gate and Training (test_expedition_training_source_loss runtime)
plus the token-less gift return of test_city_peaceful_acquisition. Native
delivery is simulated; LOCAL only.
"""
import unittest
from unittest.mock import patch

from lupa.lua51 import LuaRuntime
import test_store_write_boundaries as cities
import test_expedition_training_source_loss as training
from test_city_peaceful_acquisition import SETUP as PEACE

RETURN = """
key=T.key(home);token=T.props()[key].base.token
T.loss(home,3,50);home.s.values.TOKEN=nil
mapTransfer(home,0,902);final(home,CityTransferTypes.BY_GIFT)
assert(T.props()[key].stage=='ACTIVE' and home:GetID()==902 and home:GetProperty('SPC_DEV_BINDING_B013_TOKEN')==nil)
assert(T.control(home).specialization=='CULTURE' and T.control(home).active==4)
function proven(c,id)return SPCNetworkInput.ReferenceParts(0,id,c:GetX(),c:GetY(),token)end
"""


CAPTURE = """
rows={}
function bindListeners(P,out)
 include('ExpeditionTrainingDiagnostics')
 SPCExpeditionTrainingDiagnostics.New=function()return {Record=function(stage,row)rows[#rows+1]={stage=stage,row=row}end}end
 out.Training=SPCExpeditionTrainingDiagnostics.Training(P)
end
"""


def runtime(capture=False):
    with patch.object(cities, "LuaRuntime", LuaRuntime):
        vm = cities.fixture()
    if capture:
        vm.execute(CAPTURE)
    vm.execute(training.SETUP)
    vm.execute(PEACE.replace("T.start()\n", ""))
    vm.execute(RETURN)
    return vm


class ReturnedSource(unittest.TestCase):
    def test_returned_city_trains_with_the_store_proved_reference(self):
        runtime().execute("""
        assert(request(home,'SYNC','sync_R').eligible)
        local r=request(home,'RESERVE','reserve_R');assert(r.reserved,r.error)
        home.trainingCount=1;local c=request(home,'CONFIRM','confirm_R','reserve_R');assert(c.confirmed,c.error)
        entity(71);Events.UnitAddedToMap.Fire(0,71);Events.GameCoreEventPublishComplete.Fire()
        local s=capacity.Read(0)
        assert(s.sourceCity==902 and s.trainingBorn==71 and s.sourceRef==proven(home,902))
        assert(home:GetProperty('SPC_DEV_BINDING_B013_TOKEN')==nil,'no binding property is written back')
        """)

    def test_gate_create_accepts_the_returned_source_identity(self):
        runtime().execute("""
        shared.ExpeditionGate.Request(0,{Action='CREATE',Token='create_R',CityID=home:GetID()})
        local e=ExposedMembers.SPC_ExpeditionGateReply.error
        -- The fixture has no expedition unit row: the next check after the source identity stops it.
        assert(e=='TEST_DATABASE_NOT_READY',tostring(e))
        """)

    def test_conflicting_property_is_rejected(self):
        runtime().execute("""
        home.s.values.TOKEN='FOREIGN_TOKEN'
        assert(not request(home,'SYNC','sync_C').eligible)
        local r=request(home,'RESERVE','reserve_C');assert(not r.reserved and r.error=='PROGRESSION_BINDING_CONFLICT',tostring(r.error))
        shared.ExpeditionGate.Request(0,{Action='CREATE',Token='create_C',CityID=home:GetID()})
        assert(ExposedMembers.SPC_ExpeditionGateReply.error=='PROGRESSION_BINDING_CONFLICT')
        """)

    def test_replacement_city_at_the_site_has_no_source_identity(self):
        runtime().execute("""
        local n=T.fresh(5);n.s.ref.x=home.s.ref.x;n.s.ref.y=home.s.ref.y;n.s.ref.cityID=903
        local ok,e=pcall(SPCExpeditionSpyGate.SourceReference,shared,n)
        assert(not ok and tostring(e):find('PROGRESSION_REFERENCE_CHANGED',1,true),tostring(e))
        """)

    def test_ordinary_city_reference_is_unchanged(self):
        runtime().execute("""
        assert(SPCExpeditionSpyGate.SourceReference(shared,other)==SPCNetworkInput.Reference(other))
        local ok,e=pcall(SPCExpeditionSpyGate.SourceReference,shared,other,'WRONG_TOKEN')
        assert(not ok and tostring(e):find('SOURCE_REFERENCE_UNKNOWN',1,true))
        """)

    def test_source_change_after_reservation_still_stops_training(self):
        runtime().execute("""
        assert(request(home,'RESERVE','reserve_S').reserved)
        home.s.ref.owner=9;home.s.ref.cityID=905
        Events.PlayerTurnActivated.Fire(0)
        assert(capacity.Read(0).stop=='TRAINING_SOURCE_CHANGED',tostring(capacity.Read(0).stop))
        """)

    def test_sync_rejection_records_the_reason_code(self):
        runtime(capture=True).execute("""
        home.s.values.TOKEN='FOREIGN_TOKEN'
        assert(not request(home,'SYNC','sync_D').eligible)
        local hit
        for _,r in ipairs(rows)do if r.stage=='TRAINING_SYNC_FACTS' and r.row.requestKey=='sync_D' then hit=r.row end end
        assert(hit and hit.reason=='FACTS_INELIGIBLE' and hit.readErrorCode=='PROGRESSION_BINDING_CONFLICT',hit and tostring(hit.readErrorCode))
        """)


if __name__ == '__main__':
    unittest.main()
