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
local owner,failed=...
local other=failed==1 and 2 or 1
sample(1,1,1)
local target=shared[owner]
local f=shared.GreatWorkFacts
local cities={a,b}
local function value(cid)
 local c=cities[cid]
 if owner=='CultureInspiration' then return (inspiration(c))end
 if owner=='CultureMeaning' then return (finalAmount(c,'SCIENCE'))end
 return (total(c))
end
local before={value(1),value(2)}
assert(before[1]>0 and before[2]>0)
local attempts={0,0}
local audit=target.Audit
local call=audit
target.Audit=function(scope)
 local cid=scope.city
 attempts[cid]=attempts[cid]+1
 return call(scope)
end
local function checkSiblings()
 assert(f.ack==2 and f.acceptedSeq==2 and f.state=='VERIFIED' and not f.lastError)
 if owner=='DialogueEffects' then return end
 for _,name in ipairs({'CultureAesthetic','CultureMeaning','CultureInspiration'})do
  if name~=owner then assert(f.ConsumerStatus(name).pending==0)end
 end
 if owner~='CultureAesthetic' then assert(total(a)==0 and total(b)==0)end
 if owner~='CultureMeaning' then assert(meaningCount(a)==0 and meaningCount(b)==0)end
 if owner~='CultureInspiration' then assert(inspiration(a)==0 and inspiration(b)==0)end
end
local function recover(first,second)
 -- A new accepted sample can carry identical facts. A settled one stays idle.
 sample(3,0,0)
 assert(attempts[1]==first and attempts[2]==second)
 assert(f.ConsumerStatus(owner).pending==0 and not f.consumerError)
 assert(value(1)==0 and value(2)==0)
 if owner=='DialogueEffects' then
  assert(a.history.total==5 and b.history.total==10)
 else
  assert(inspiration(a)==0 and inspiration(b)==0)
  assert(meaningCount(a)==0 and meaningCount(b)==0)
  assert(total(a)==0 and total(b)==0)
 end
 local settled=writes
 sample(4,0,0)
 assert(attempts[1]==first and attempts[2]==second and writes==settled)
end
"""


class CityReceipts(unittest.TestCase):
    def check_cities(self, scenario):
        cases = (
            (culture.CultureProjection, ('CultureAesthetic', 'CultureMeaning', 'CultureInspiration')),
            (dialogue.Dialogue, ('DialogueEffects',)),
        )
        for fixture, owners in cases:
            with projections(fixture) as case:
                for owner in owners:
                    for failed in (1, 2):
                        with self.subTest(owner=owner, city=failed):
                            case.fixture(real=True).execute(TWO_CITIES + scenario, owner, failed)

    def test_unknown_collection_holds_only_the_unavailable_city(self):
        self.check_cities("""
        local p=packet(2,0,0)
        p.Valid=0
        p.FactsRefs=p.FactsRefs:gsub(failed..',([0-9a-f]+),1;',failed..',%1,0;')
        meaningRequest(0,p)
        assert(f.acceptedSeq==2 and f.state=='UNKNOWN' and f.ConsumerStatus(owner).pending==1)
        assert(attempts[1]==1 and attempts[2]==1)
        assert(value(failed)==before[failed] and value(other)==0)
        if failed==1 then recover(2,1)else recover(1,2)end
        """)

    def test_failure_inside_audit_returns_only_the_failed_city(self):
        self.check_cities("""
        -- Keep the real Audit and fail one of its input reads.
        local summary=f.Summary
        local injected=false
        f.Summary=function(pid,cid,placements)
         if target.busy and cid==failed and not injected then
          injected=true;error('CITY_WORKS_READ_FAILED',0)
         end
         return summary(pid,cid,placements)
        end
        sample(2,0,0)
        checkSiblings()
        local held=f.ConsumerStatus(owner)
        assert(injected and held.pending==1 and held.error:find('CITY_WORKS_READ_FAILED'))
        assert(attempts[1]==1 and attempts[2]==1)
        assert(value(failed)==before[failed] and value(other)==0)
        if failed==1 then recover(2,1)else recover(1,2)end
        """)

    def test_escaping_audit_exception_stops_batch_and_records_original_cause(self):
        self.check_cities("""
        -- Fail before the real audit can return any city result.
        local message='CITY_AUDIT_EXCEPTION_'..string.rep('x',360)..'_END'
        call=function(scope)
         if scope.city==failed and attempts[failed]==1 then error(message,0)end
         return audit(scope)
        end
        sample(2,0,0)
        checkSiblings()
        local held=f.ConsumerStatus(owner)
        assert(held.pending==2 and held.error:find('CITY_AUDIT_EXCEPTION'))
        assert(attempts[1]==1 and attempts[2]==(failed==1 and 0 or 1))
        -- Work before the exception remains applied but is unacknowledged.
        assert(value(1)==(failed==1 and before[1] or 0) and value(2)==before[2])
        local seen=0
        for _,entry in ipairs(shared.ErrorLog.entries)do
         if entry.text:find('CITY_AUDIT_EXCEPTION')then
          assert(entry.label=='GreatWorkFacts:'..owner..':0:'..failed and entry.text==message)
          seen=seen+entry.count
         end
        end
        assert(seen==1)
        recover(2,failed==1 and 1 or 2)
        """)

    def test_reentrant_sample_survives_an_exception_in_the_previous_call(self):
        with projections(culture.CultureProjection) as case:
            case.fixture(real=True).execute("""
            sample(1,1,1)
            local f=shared.GreatWorkFacts
            local audit=meaning.Audit
            local visits={}
            meaning.Audit=function(scope)
             visits[#visits+1]=scope.city
             if #visits==2 then sample(3,1,0);error('OLD_BATCH_INTERRUPTED',0)end
             return audit(scope)
            end
            sample(2,0,0)
            assert(f.acceptedSeq==3 and not f.consumerError and f.ConsumerStatus('CultureMeaning').pending==0)
            assert(table.concat(visits,',')=='1,2,1,2')
            assert(finalAmount(a,'SCIENCE')==3 and finalAmount(b,'SCIENCE')==0)
            local last=shared.ErrorLog.entries[#shared.ErrorLog.entries]
            assert(last.label=='GreatWorkFacts:CultureMeaning:0:2' and last.text=='OLD_BATCH_INTERRUPTED')
            sample(4,1,0);assert(#visits==4)
            """)

    def test_startup_splits_local_failures_but_whole_call_failure_stays_pending(self):
        with projections(culture.CultureProjection) as case:
            case.fixture(real=True, ready=False).execute("""
            local f=shared.GreatWorkFacts
            local audit=meaning.Audit
            local calls=0
            meaning.Audit=function()calls=calls+1;error('INITIAL_CALL_FAILURE',0)end
            sample(1,1,1)
            assert(calls==1 and f.ConsumerStatus('CultureMeaning').pending==2)
            local last=shared.ErrorLog.entries[#shared.ErrorLog.entries]
            assert(last.label=='GreatWorkFacts:CultureMeaning:0' and last.text=='INITIAL_CALL_FAILURE')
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
