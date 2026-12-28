"""7C. Real collection owners and receiver with Lua 5.1. No native timing claims."""
import unittest
from unittest.mock import patch

from refactor_harness import ROOT, TrackedLua51, legacy_source_observation
from test_current_cold_effects import projections
from test_culture_meaning_probe import bind_actual_request
import test_p0_k as slots
import test_refactor_s5d3 as dialogue
import test_refactor_s5d4c5 as culture


def transport(before=""):
    with legacy_source_observation(), patch.object(slots, "LuaRuntime", TrackedLua51):
        fx = slots.Fixture()
        fx.include("LegacyCleanup")
        bind_actual_request(fx.lua)
        fx.check(slots.PRODUCER + """
        shared.LegacyCleanup={RegisterPostCleanup=function()end}
        SPCGreatWorkFacts.StartDialogueTransport(P,shared)
        function UI.RequestPlayerOperation(pid,op,p)
         lastPacket=p;requestLog[#requestLog+1]=p
         if ackMode=='both'then meaningRequest(pid,p)end
         return true
        end
        f=shared.GreatWorkFacts
        function pulse()fire('SystemUpdateUI')end
        function recollect()fire('DiplomacyDealEnacted');pulse()end
        """ + before)
        fx.lua.execute((ROOT / "Mod/UI/DialogueRefresh.lua").read_text())
        fx.check("init();ui=ExposedMembers.SPC_DialogueBackground")
        return fx


class Transport(unittest.TestCase):
    def test_processed_rejection_allows_next_equal_observation(self):
        fx = transport("""
        a.slots[10]={100}
        local send=UI.RequestPlayerOperation
        UI.RequestPlayerOperation=function(...)
         local find=collection.FindID
         collection.FindID=function()return nil end
         send(...)
         collection.FindID=find
         UI.RequestPlayerOperation=send
         return true
        end
        """)
        fx.check("""
        assert(f.ack==1 and shared.Dialogue.seq[0]==1 and f.lastError=='GW_CITY_UNAVAILABLE')
        assert(f.state=='UNKNOWN' and ui.state=='IDLE' and not shared.Dialogue.paired[0])
        for i=1,100 do pulse()end
        assert(ui.scans==1 and ui.sends==1 and ui.retries==0)
        recollect()
        assert(ui.sends==2 and f.ack==2 and f.state=='VERIFIED' and not f.lastError)
        assert(shared.Dialogue.paired[0].seq==2 and shared.RequestIngress.count==2)
        assert(f.Summary(0,7).count==1 and requestLog[1].FactsData==requestLog[2].FactsData)
        recollect()
        assert(ui.scans==3 and ui.sends==2 and ui.retries==0)
        """)

    def test_accepted_unknown_deduplicates_and_does_not_wait_for_effects(self):
        fx = transport("""
        a.failSlots=true
        calls=0
        f.RegisterConsumer('Held',function()calls=calls+1;error('EFFECT_HELD')end)
        """)
        fx.check("""
        assert(f.state=='UNKNOWN' and not f.lastError and f.ConsumerStatus('Held').pending==3)
        recollect()
        assert(ui.sends==1 and calls==1 and ui.state=='COLLECT_ERROR')
        a.failSlots=false;recollect()
        assert(ui.sends==2 and f.state=='VERIFIED' and calls==2)
        assert(f.ConsumerStatus('Held').error:find('EFFECT_HELD'))
        """)

    def test_late_rejection_with_queued_observation_and_epoch_reset(self):
        fx = transport("ackMode='none'")
        fx.check("""
        local first=lastPacket
        recollect()
        assert(ui.sends==1 and ui.scans==1 and ui.state=='WAIT_ACK')
        first.FactsCount=1
        meaningRequest(0,first);assert(f.lastError and shared.Dialogue.seq[0]==1)
        ackMode='both';pulse()
        assert(ui.sends==2 and f.ack==2 and f.state=='VERIFIED' and ui.retries==0)
        local previous=lastPacket
        f.Reset();pulse()
        assert(ui.sends==3 and f.ack==3 and f.state=='VERIFIED')
        assert(not f.Receive(0,previous))
        recollect()
        assert(ui.sends==3 and f.state=='VERIFIED')
        """)

    def test_unexpected_request_and_receipt_exceptions_keep_causes(self):
        fx = transport("""
        local receive=f.Receive
        f.Receive=function(...)f.Receive=receive;error('UNEXPECTED_RECEIVER',0)end
        """)
        fx.check("""
        assert(f.lastError=='GW_RECEIVE_EXCEPTION' and shared.Dialogue.seq[0]==1)
        assert(shared.ErrorLog.entries[1].text=='UNEXPECTED_RECEIVER')
        shared.CultureMeaning={CollectionConfirmed=function()error('UNEXPECTED_STARTUP',0)end}
        shared.Dialogue.ConfirmSamplePair=function()error('UNEXPECTED_PAIR',0)end
        for i=1,3 do pulse()end
        assert(ui.retries==1 and f.state=='VERIFIED' and f.ack==1 and ui.state=='IDLE')
        a.slots[10]={100};recollect()
        assert(f.ack==2 and f.Summary(0,7).count==1)
        assert(shared.CultureMeaning.error=='GW_CONSUMER_READY_FAILED')
        local reasons={}
        for _,entry in ipairs(shared.ErrorLog.entries)do reasons[entry.text]=true end
        assert(reasons.UNEXPECTED_RECEIVER and reasons.UNEXPECTED_STARTUP and reasons.UNEXPECTED_PAIR)
        """)

    def test_explicit_shutdown_releases_session_and_all_handlers(self):
        with legacy_source_observation(), patch.object(slots, "LuaRuntime", TrackedLua51):
            slots.Fixture().check("""
            for i=1,8 do
             local old=shared.GreatWorkFacts
             old.RegisterConsumer('Held',function()error('SESSION_FAILURE')end)
             assert(receive(1,sampleRows()) and old.ConsumerStatus('Held').pending==3)
             assert(#Events.GreatWorkCreated.list==1 and #Events.GreatWorkMoved.list==1)
             local stale=packet(2,sampleRows())
             old.Shutdown()
             assert(not shared.GreatWorkFacts and not old.ConsumerStatus('Held'))
             assert(not old.Receive(0,stale))
             for _,e in pairs(Events)do assert(#e.list==0)end
             exits={};returns={};SPCGreatWorkFacts.Start(P,shared)
             assert(shared.GreatWorkFacts.epoch>old.epoch and not shared.GreatWorkFacts.acceptedSeq)
            end
            assert(propertyWrites==0 and carrierWrites==0)
            """)


TWO_CITIES = """
sample(1,1,1)
local target=shared[owner]
local audit=target.Audit
local attempts={0,0}
target.Audit=function(scope)
 local cid=scope.city
 attempts[cid]=attempts[cid]+1
 if cid==1 and attempts[1]==1 then error('CITY_ONE_BROKEN',0)end
 return audit(scope)
end
local f=shared.GreatWorkFacts
sample(2,0,0)
local held=f.ConsumerStatus(owner)
assert(held.pending==1 and held.error:find('CITY_ONE_BROKEN'),owner)
assert(attempts[1]==1 and attempts[2]==1)
assert(f.ack==2 and f.state=='VERIFIED' and not f.lastError)
local seen=false
for _,entry in ipairs(shared.ErrorLog.entries)do
 if entry.text:find('CITY_ONE_BROKEN')then seen=true end
end
assert(seen)
sample(3,0,0)
assert(attempts[1]==2 and attempts[2]==1)
assert(f.ConsumerStatus(owner).pending==0 and not f.consumerError)
sample(4,0,0)
assert(attempts[1]==2 and attempts[2]==1)
"""


class CityReceipts(unittest.TestCase):
    def test_three_owners_isolate_each_city_after_a_throw(self):
        with projections(culture.CultureProjection) as case:
            for owner in ("CultureAesthetic", "CultureMeaning", "CultureInspiration"):
                with self.subTest(owner=owner):
                    lua = case.fixture(real=True)
                    lua.globals().owner = owner
                    lua.execute(TWO_CITIES + """
                    assert(inspiration(a)==0 and inspiration(b)==0)
                    assert(meaningCount(a)==0 and meaningCount(b)==0)
                    assert(total(a)==0 and total(b)==0)
                    """)

    def test_dialogue_keeps_other_city_and_history(self):
        with projections(dialogue.Dialogue) as case:
            lua = case.fixture(real=True)
            lua.globals().owner = "DialogueEffects"
            lua.execute(TWO_CITIES + """
            assert(total(a)==0 and total(b)==0 and a.history.total==5 and b.history.total==10)
            """)

    def test_startup_splits_local_failures_but_whole_call_failure_stays_pending(self):
        with projections(culture.CultureProjection) as case:
            case.fixture(real=True, ready=False).execute("""
            local f=shared.GreatWorkFacts
            local audit=meaning.Audit
            local calls=0
            meaning.Audit=function()calls=calls+1;error('INITIAL_CALL_FAILURE')end
            sample(1,1,1)
            assert(calls==1 and f.ConsumerStatus('CultureMeaning').pending==2)
            assert(inspiration(a)==3 and inspiration(b)==3)
            meaning.Audit=audit
            local p=packet(2,0,1)
            p.FactsRefs=p.FactsRefs:gsub('^1,([0-9a-f]+),1;', '1,%1,0;')
            p.Valid=0;meaningRequest(0,p)
            assert(meaning.ready and meaning.errors['0:1'] and not meaning.errors['0:2'])
            assert(f.ConsumerStatus('CultureMeaning').pending==1)
            assert(finalAmount(b,'SCIENCE')==3)
            local visits={}
            meaning.Audit=function(scope)visits[#visits+1]=scope.city;return audit(scope)end
            sample(3,1,1)
            assert(#visits==1 and visits[1]==1 and not f.consumerError)
            """)

    def test_newer_pending_item_survives_return_of_previous_call(self):
        fx = transport()
        fx.check("""
        local calls=0
        f.RegisterConsumer('Nested',function(pid,ids)
         calls=calls+1
         if calls==1 then
          assert(#ids==2)
          assert(receive(3,{{7,10,0,100,'GREATWORK_BHASA_1'}}))
         else assert(calls==2 and #ids==1 and ids[1]==8)end
        end)
        assert(receive(2,{{7,10,0,100,'GREATWORK_BHASA_1'},{8,10,0,101,'GREATWORK_BHASA_1'}}))
        assert(calls==2 and f.ack==3 and f.ConsumerStatus('Nested').pending==0)
        """)


class InspirationScope(unittest.TestCase):
    def test_d_only_skips_inspiration_but_capacity_and_health_still_apply(self):
        with projections(culture.CultureProjection) as case:
            case.fixture().execute("""
            local fc=shared.FactChanges
            resetAudits()
            fc.Emit({owner=0,cityID=1,kinds={'D'},cause='RELATED_DEPTH'});pp()
            assert(audits.CultureMeaning==1 and audits.CultureAesthetic==1)
            assert(not audits.CultureInspiration and inspiration(a)==6)
            a.active=3;shared.NativeFacts.Capacity(0,{1});pp()
            assert(audits.CultureInspiration==1 and inspiration(a)==0 and inspiration(b)==6)
            a.active=4;shared.NativeFacts.Capacity(0,{1});pp()
            assert(audits.CultureInspiration==2 and inspiration(a)==6)
            local id=ownID('CultureInspiration',a)
            loss(a,id);pp()
            assert(audits.CultureInspiration==3 and a.present[id])
            for n=1,100 do pp()end
            assert(audits.CultureInspiration==3)
            """)
