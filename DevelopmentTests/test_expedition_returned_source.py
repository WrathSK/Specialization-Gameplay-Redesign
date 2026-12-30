"""B574 (B566 audit C6): a returned Culture IV city the Store has proved keeps
one source identity across training eligibility, reservation, exact lookup,
creation and birth, even when the native binding property is gone.

Real Store, Gate and Training (test_expedition_training_source_loss runtime)
plus the token-less gift return of test_city_peaceful_acquisition. Native
delivery is simulated; LOCAL only.
"""
from itertools import product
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

    def test_gate_accepts_the_returned_source_identity_for_training_only(self):
        runtime().execute("""
        local id=home:GetID()
        assert(SPCExpeditionSpyGate.SourceReference(shared,home,token)==proven(home,id))
        local writes=teamWrites
        shared.ExpeditionGate.Request(0,{Action='CREATE',Token='create_R',CityID=id})
        assert(ExposedMembers.SPC_ExpeditionGateReply.error=='BAD_ACTION' and teamWrites==writes)
        capacity.Reserve(0,id,'return')
        assert(capacity.Read(0).sourceRef==proven(home,id))
        """)

    def test_conflicting_property_is_rejected(self):
        runtime().execute("""
        home.s.values.TOKEN='FOREIGN_TOKEN'
        assert(not request(home,'SYNC','sync_C').eligible)
        local r=request(home,'RESERVE','reserve_C');assert(not r.reserved and r.error=='PROGRESSION_BINDING_CONFLICT',tostring(r.error))
        local ok,err=pcall(SPCExpeditionSpyGate.SourceReference,shared,home,token)
        assert(not ok and tostring(err):find('PROGRESSION_BINDING_CONFLICT',1,true),tostring(err))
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
        local read=shared.EffectiveFacts.Read
        shared.EffectiveFacts.Read=function(pid,c)
         local f=read(pid,c);f.active=3;return f
        end
        assert(not request(home,'SYNC','below_IV').eligible)
        local denial=rows[#rows].row
        assert(denial.active==3 and denial.reason=='CULTURE_ACTIVE_IV_REQUIRED' and not denial.readErrorCode)
        shared.EffectiveFacts.Read=read
        home.s.values.TOKEN='FOREIGN_TOKEN'
        assert(not request(home,'SYNC','sync_D').eligible)
        local hit
        for _,r in ipairs(rows)do if r.stage=='TRAINING_SYNC_FACTS' and r.row.requestKey=='sync_D' then hit=r.row end end
        assert(hit and hit.reason=='FACTS_READ_FAILED' and hit.readErrorCode=='PROGRESSION_BINDING_CONFLICT',hit and tostring(hit.readErrorCode))
        """)

    def test_known_lower_level_is_ineligible_and_reservation_stays_strict(self):
        runtime().execute("""
        local read=shared.EffectiveFacts.Read
        for i,level in ipairs({0,3})do
         shared.EffectiveFacts.Read=function(pid,c)
          local f=read(pid,c);f.active=level;return f
         end
         assert(not request(home,'SYNC','lower'..i).eligible)
         assert(not shared.ExpeditionTraining.lastSyncFailure)
        end
        local r=request(home,'RESERVE','denied')
        assert(not r.reserved and r.error=='CULTURE_ACTIVE_IV_REQUIRED' and teamWrites==0)
        shared.EffectiveFacts.Read=read
        assert(request(home,'SYNC','restored').eligible)
        """)

    def test_native_message_before_stack_keeps_the_fact_failure(self):
        runtime().execute(r"""
        shared.EffectiveFacts.Read=function()
         error("PROGRESSION_HELD\nstack traceback:\n\tMod/ExpeditionTraining.lua:91: in function 'eligible'",0)
        end
        assert(not request(home,'SYNC','held').eligible)
        local e=shared.ExpeditionTraining.lastSyncFailure
        assert(e.reason=='PROGRESSION_HELD' and e.detail:find('PROGRESSION_HELD',1,true))
        assert(request(home,'RESERVE','held_reserve').error==e.reason)
        assert(teamWrites==0)
        """)


class ReturnedTrainingExit(unittest.TestCase):
    """Use real capacity arrivals, Store transfers, training and release checks."""

    def session(self, returned_id=902, combat=False, retain=False):
        with patch.object(cities, "LuaRuntime", LuaRuntime), \
                patch.object(cities, "instrument_store", lambda source: source):
            vm = cities.fixture()
        vm.execute(training.SETUP)
        vm.execute(PEACE.replace("T.start()\n", ""))
        vm.execute("""
        include('ManagementCapacity');include('NativeFacts')
        Players[0].GetGovernors=function()return {GetGovernorPoints=function()return 12 end}end
        local write=Game.SetProperty
        Game.SetProperty=function(self,k,v)
         if k==SPCManagementCapacity.KEY..'0' then T.propsSet(k,v);return end
         return write(self,k,v)
        end
        local cap
        function publish()Events.GameCoreEventPublishComplete.Fire()end
        function startCapacity()
         SPCNativeFacts.New(P,shared)
         cap=SPCManagementCapacity.Start(P,shared)
         shared.EffectiveFacts.Invalidate()
        end
        function reload()
         T.reload();startCapacity();bootExpedition();Events.LoadScreenClose.Fire();publish()
        end
        function allocate()
         cap.Set(0,{[home:GetID()]=4,[other:GetID()]=4})
         for i=1,4 do T.turn(1);publish()end
         assert(cap.Effective(0,home)==4 and T.control(home).active==4 and T.control(other).active==4)
        end
        local key=T.key(home)
        function record()return T.props()[key]end
        function transfer(owner,id,combat,intermediate)
         local old,prior,x,y=home:GetOwner(),home:GetID(),home:GetX(),home:GetY()
         home.s.ref.owner,home.s.ref.cityID=owner,id
         GameEvents.CityBuilt.Fire(owner,id,x,y)
         if intermediate then publish()end
         if combat then GameEvents.CityConquered.Fire(owner,old,id,x,y)end
         Events.CityRemovedFromMap.Fire(old,prior)
         Events.CityAddedToMap.Fire(owner,id,x,y);Events.CityInitialized.Fire(owner,id,x,y)
         final(home,combat and CityTransferTypes.BY_COMBAT or CityTransferTypes.BY_GIFT,old)
        end
        function recover(id,combat,retain)
         T.turn(1)
         if not retain then home.s.values.TOKEN=nil end
         transfer(0,id,combat,not combat);publish()
         assert(record().stage=='ACTIVE' and record().current.cityID==id)
         assert(T.control(home).potential==4 and T.control(home).active==0)
         allocate()
        end
        function checkRelease()
         local s=capacity.Read(0)
         assert(s.phase=='ENDED',tostring(s.stop))
         assert(not home.buildings[777] and shared.CityProgressionStore.Status(home).exitStatus=='WITHDRAWN')
         local writes=teamWrites
         shared.CityProgressionStore.ExitConfirmed();publish();reload()
         assert(teamWrites==writes and capacity.Read(0).phase=='ENDED')
         checkOther(true,'released')
         assert(request(other,'RESERVE','reserve_B').reserved)
        end
        startCapacity();allocate()
        transfer(3,448,false,true);publish()
        assert(record().stage=='HELD_TRANSFER' and shared.CityProgressionStore.Status(home).exitStatus=='WITHDRAWN')
        recover(...)
        """, returned_id, combat, retain)
        return vm

    def test_second_loss_honors_queue_and_cancellation_order(self):
        flags = (False, True)
        timings = ('none', 'queue', 'queue_published', 'cancel', 'cancel_after')
        for cid, combat, retain, early, timing in product((101, 902), flags, flags, flags, timings):
            with self.subTest(city=cid, combat=combat, retain=retain, early=early, timing=timing):
                self.session(cid, combat, retain).execute("""
                local early,timing=...
                reserveHome()
                local source=home:GetID()
                assert(capacity.Read(0).sourceCity==source)
                home.trainingCount=0
                if timing=='cancel' then cancelNotice()
                elseif timing=='queue' or timing=='queue_published' then
                 Events.CityProductionQueueChanged.Fire(0,source)
                 if timing=='queue_published' then publish()end
                end
                local cancelled=timing=='cancel' or timing=='queue_published'
                transfer(9,901,false,early)
                local s=capacity.Read(0)
                assert(record().loss.origin.cityID==101 and record().current.cityID==source)
                if cancelled then assert(s.phase=='ENDED')
                else
                 assert(s.phase=='HELD' and s.stop==capacity.TransferredOrder,tostring(s.stop))
                 checkOther(false,'before_publish')
                end
                publish()
                if timing=='cancel_after' then Events.CityProductionCompleted.Fire(0,source,0,90,true);publish()end
                assert(offReads==(cancelled and 0 or 1))
                checkRelease()
                """, early, timing)

    def test_latest_of_two_returns_survives_foreign_hops_and_load(self):
        for load, retain, combat, hop in product((False, True), repeat=4):
            with self.subTest(load=load, retain=retain, combat=combat, hop=hop):
                self.session(902, combat, retain).execute("""
                local load,retain,combat,hop=...
                transfer(3,1802,true,false);publish()
                if hop then transfer(6,2014,true,false);publish();assert(record().loss.target.cityID==2014)end
                recover(2902,combat,retain)
                if load then reload()end
                reserveHome();home.trainingCount=0
                transfer(9,3100,false,false);publish()
                assert(record().loss.origin.cityID==101 and record().current.cityID==2902)
                assert(record().loss.target.cityID==3100)
                checkRelease()
                """, load, retain, combat, hop)

    def test_returned_source_still_needs_absence_and_no_positive_receipt(self):
        for case in ('off_map', 'unknown', 'present', 'birth', 'complete', 'during_removal'):
            with self.subTest(case=case):
                self.session().execute("""
                local case=...
                reserveHome();home.trainingCount=0
                if case=='off_map' then offMap=1
                elseif case=='unknown' then offMap=nil
                elseif case=='present' then entity(71)
                elseif case=='birth' then entity(71);Events.UnitAddedToMap.Fire(0,71)
                elseif case=='complete' then Events.CityProductionCompleted.Fire(0,902,0,90,false)
                else
                 local remove=P.RemoveBuilding
                 P.RemoveBuilding=function(b,id)
                  remove(b,id);Events.CityProductionCompleted.Fire(0,902,0,90,false)
                 end
                end
                transfer(9,901,false,false);publish()
                local s=capacity.Read(0)
                assert(s.phase=='HELD' and s.sourceCity==902 and not home.buildings[777])
                if case=='during_removal' then
                 assert(s.stop=='TRAINING_SOURCE_RECEIPT_CONFLICT' and offReads==0)
                elseif case=='birth' or case=='complete' then
                 assert(s.stop=='TRAINING_SOURCE_LOST' and offReads==0)
                 assert(case=='birth' and s.trainingBorn==71 or case=='complete' and s.trainingCompleted)
                else
                 assert(s.stop==capacity.TransferredOrder and offReads==1)
                end
                checkOther(false,'blocked');reload();checkOther(false,'still_blocked')
                assert(not request(other,'RESERVE','blocked_B').reserved)
                """, case)

    def test_failed_marker_withdrawal_keeps_the_departing_id_on_turn_retry(self):
        self.session().execute("""
        reserveHome();home.trainingCount=0
        local remove=P.RemoveBuilding
        P.RemoveBuilding=function()end
        transfer(9,901,false,false);publish()
        assert(home.buildings[777] and shared.CityProgressionStore.Status(home).exitStatus=='PARTIAL_HELD')
        assert(capacity.Read(0).stop=='TRAINING_SOURCE_CHANGED' and offReads==0)
        checkOther(false,'pending')
        P.RemoveBuilding=remove
        T.turn(1)
        assert(capacity.Read(0).stop==capacity.TransferredOrder and offReads==0)
        publish();assert(offReads==1);checkRelease()
        """)


if __name__ == '__main__':
    unittest.main()
