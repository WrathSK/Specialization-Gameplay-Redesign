"""Startup delivery and proof accounting with real Lua owners, mocked native timing.

These are allowed orderings, not evidence of a particular native interleaving.
"""
import unittest

from refactor_harness import legacy_source_observation
from test_network_research_receipts import CULTURE, session


START = """
shared.GreatWorkFacts={RegisterConsumer=function(name,fn) receiveWorks=fn end,Summary=function(pid,id)
 return {hasConfirmed=true,availability='KNOWN',reference=SPCNetworkInput.Reference(cities[id]),eraCount=0}
end}
include('CultureAesthetic')
SPCCultureAesthetic.Start(P,shared);ca=shared.CultureAesthetic
local info0=P.Info
local old={}
for _,id in ipairs(SPCTombstones.Names('Lv4Culture'))do old[id]=true end
P.Info=function(t,id)
 if t=='Buildings' and (id==SPCCultureAesthetic.Carrier or old[id])then
  return {Index=id,BuildingType=id,PrereqDistrict='DISTRICT_CITY_CENTER',CitizenSlots=0,Housing=0,InternalOnly=1}
 elseif t=='Modifiers' and type(id)=='string' and id:find('SPC_CULTURE_AESTHETIC_')==1 then
  return {ModifierType='MODIFIER_CITY_DISTRICTS_ADJUST_TOURISM_CHANGE'}
 end
 return info0(t,id)
end
shared.Lv3Effects={Audit=function()end,WithdrawCulture=function(c)return true end}
for _,c in pairs(cities)do c.active=0 end; shared.ResearchExchange.ready=true
local census=shared.DistrictCompleteness
include('DistrictCompleteness')
SPCDistrictCompleteness.Start(P,shared)
local dc=shared.DistrictCompleteness
dc.ReadFacts=census.ReadFacts;dc.Read=census.Read
shared.CityProgressionStore.HistoryStartStatus=function()return 'EXISTING' end
chair.ready=false;shared.ResearchExchange.ready=false
function ownerD()dc.MarkDirty(0,nil,'UI_FACTS_DIRTY');shared.NativeFacts.Workers({player=0},'UI_FACTS_DIRTY')end
function cityD(id)dc.MarkDirty(0,id)end
function readyNow()receiveWorks(0,{1},nil)end
"""


def startup(observer='results.FactDelivery'):
    with legacy_source_observation():
        lua = session(cold=True)
        lua.execute(START)
        lua.execute(f"""
fc=SPCFactChanges.New(shared,{observer})
bindings=SPCFactConsumerBindings.New(shared)
fixturePublication()
""")
        return lua


def events(lua, name, phase=None):
    return [row for row in lua.eval("ExposedMembers.SPC_B205TrainingTrace.entries").values()
            if row.stage == 'FACT_DELIVERY' and row.deliveryConsumer == 'Binding_' + name
            and (not phase or row.phase == phase)]


def cold_effect():
    lua = session(CULTURE, cold=True)
    lua.execute("""
fire('LoadScreenClose')
shared.NativeFacts.Capacity(0,{5});drain()
assert(fc.errors.Binding_CultureNetwork and fc.retryReady==0)
""")
    return lua


class StartupDelivery(unittest.TestCase):
    def test_refusals_preserve_per_city_causes_and_first_specific_failure(self):
        lua = startup()
        lua.execute(r"""
shared.ResearchApply.AcceptFact=function(s)
 if s.city==1 then return false end
 if s.city==2 then error("PROGRESSION_HELD\nstack traceback:\n\t/Native.lua:99: in function",0)end
 if s.city==3 then return false,'FACT_OWNER_BUSY'end
 return true
end
shared.ResearchCross=nil
shared.ResearchInfrastructure.AcceptFact=nil
for i=1,4 do cityD(i)end
drain()
assert(bindings.errors.ResearchApply:find('PROGRESSION_HELD'))
assert(bindings.errors.ResearchCross=='FACT_BINDING_TARGET_UNAVAILABLE')
assert(bindings.errors.ResearchInfrastructure=='FACT_BINDING_METHOD_MISSING ResearchInfrastructure')
""")
        rows = events(lua, 'ResearchApply', 'HELD')
        self.assertEqual({r.city: r.reason for r in rows}, {
            '1': 'FACT_BINDING_REFUSED', '2': 'PROGRESSION_HELD', '3': 'FACT_OWNER_BUSY'})
        self.assertFalse(any('Native.lua' in r.line for r in rows))
        self.assertEqual({r.reason for r in events(lua, 'ResearchCross')}, {'FACT_BINDING_TARGET_UNAVAILABLE'})
        self.assertEqual({r.reason for r in events(lua, 'ResearchInfrastructure')}, {'FACT_BINDING_METHOD_MISSING'})

    def test_four_districts_keep_separate_scopes_until_each_owner_finishes(self):
        lua = startup()
        lua.execute("for i=1,4 do cityD(i)end;drain();assert(fc.retained==12 and fc.retryReady==0)")
        for owner in ('ResearchChair', 'CultureAesthetic', 'CultureNetwork'):
            rows = events(lua, owner, 'HELD')
            self.assertEqual({r.city for r in rows}, {'1', '2', '3', '4'})
            self.assertEqual({r.deliveryScope for r in rows}, {'CITY'})
            self.assertEqual({r.deliveryCause for r in rows}, {'DISTRICT_FACTS_DIRTY'})
            self.assertEqual({r.reason for r in rows}, {
                'FACT_OWNER_NOT_READY' if owner == 'CultureAesthetic' else 'NETWORK_REFRESH_PENDING'})
            self.assertEqual(rows[-1].heldCount, '4')
        lua.execute("""
ownerD();confirm()
assert(fc.retained==5 and fc.errors.Binding_CultureAesthetic and not fc.errors.Binding_CultureNetwork)
readyNow();fixturePublication()
assert(fc.retained==0 and fc.retainedScopes==0 and fc.retryReady==0)
""")
        for name in ('ResearchChair', 'CultureNetwork'):
            held, covered = events(lua, name, 'HELD'), events(lua, name, 'COVERED')
            self.assertEqual({r.deliveryTicket for r in held}, {r.deliveryTicket for r in covered})
            self.assertEqual(len({r.relatedTicket for r in covered}), 1)
            self.assertTrue(all(int(r.relatedTicket) > int(r.deliveryTicket) for r in covered))
            self.assertEqual(covered[-1].heldCount, '0')
        self.assertEqual(events(lua, 'CultureAesthetic', 'REGISTERED')[-1].heldCount, '0')
        before = lua.eval('fc.delivered,created,removed,shared.ErrorLog.seq')
        lua.execute('for i=1,100 do fixturePublication()end')
        self.assertEqual(lua.eval('fc.delivered,created,removed,shared.ErrorLog.seq'), before)

    def test_same_scope_supersession_and_owner_wake_are_distinct(self):
        lua = startup()
        lua.execute("""
shared.DistrictCompleteness.MarkDirty(0);drain();assert(fc.retained==3)
ownerD();confirm();assert(fc.retained==1)
readyNow();fixturePublication();assert(fc.retained==0)
""")
        rows = events(lua, 'CultureAesthetic')
        self.assertTrue(all(r.deliveryScope == 'PLAYER' and r.city is None for r in rows))
        first = rows[0]
        self.assertEqual(first.reason, 'FACT_OWNER_NOT_READY')
        replacement, = [r for r in rows if r.phase == 'SUPERSEDED']
        self.assertEqual(replacement.relatedTicket, first.deliveryTicket)
        final = rows[-1]
        self.assertEqual((final.phase, final.deliveryTicket, final.heldCount),
                         ('REGISTERED', replacement.deliveryTicket, '0'))
        self.assertEqual(first.deliveryEpoch, final.deliveryEpoch)

    def test_player_proof_cannot_account_for_global_delivery(self):
        lua = startup()
        lua.execute("""
shared.DistrictCompleteness.MarkDirty(nil);drain()
ownerD();confirm();readyNow();fixturePublication()
assert(fc.retained==2 and fc.errors.Binding_CultureNetwork and fc.errors.Binding_ResearchChair)
shared.DistrictCompleteness.MarkDirty(nil);drain()
assert(fc.retained==0)
""")
        self.assertEqual(events(lua, 'CultureNetwork')[0].deliveryScope, 'GLOBAL')
        self.assertFalse(events(lua, 'CultureNetwork', 'COVERED'))

    def test_no_listener_and_throwing_listener_do_not_change_results(self):
        states = []
        for observer in ('nil', "function()error('OBSERVER_ONLY')end", 'results.FactDelivery'):
            lua = startup(observer)
            lua.execute("""
cityD(1);drain();old=fc.retained
ownerD();confirm();readyNow();fixturePublication()
""")
            states.append(lua.eval('old,fc.retained,fc.retryReady,fc.delivered,created,removed,shared.ErrorLog.seq'))
        self.assertEqual(states[1:], [states[0]] * 2)
        self.assertEqual(states[0][:3], (3, 0, 0))


class CultureProof(unittest.TestCase):
    def test_existing_traversal_witnesses_only_the_requested_holder(self):
        lua = cold_effect()
        lua.execute("""
local run=cn.AcceptFact
local store=shared.CityProgressionStore
local token,read=store.ReferenceToken,shared.EffectiveFacts.Read
cn.AcceptFact=function(scope)
 local ids={};tokens=0
 store.ReferenceToken=function(c)
  assert(c.id==5);tokens=tokens+1;return token(c)
 end
 shared.EffectiveFacts.Read=function(pid,c)
  assert(not ids[c.id]);ids[c.id]=true;return read(pid,c)
 end
 local ok,reason=run(scope)
 store.ReferenceToken=token;shared.EffectiveFacts.Read=read
 for id=1,5 do assert(ids[id])end
 return ok,reason
end
confirm();assert(tokens==1 and fc.retained==0)
dirty();confirm();assert(tokens==0 and fc.retained==0)
""")

    def test_verified_loss_updates_dependents_before_covering_source(self):
        lua = session(CULTURE)
        lua.execute("""
assert(amount(cities[2])==2)
cn.busy=true;shared.NativeFacts.Capacity(0,{3});drain();cn.busy=false
-- Capacity publishes both a city change and an owner-wide proof.
assert(fc.retained==2 and fc.retainedScopes==2 and bindings.errors.CultureNetwork=='FACT_OWNER_BUSY')
dirty();assert(fc.retained==1)
cities[3].active=3;confirm()
assert(amount(cities[2])==1 and amount(cities[3])==0 and amount(cities[4])==1)
assert(fc.retained==0 and fc.retryReady==0)
""")

    def test_retained_source_is_not_full_coverage_even_if_the_owner_accepted(self):
        lua = session(CULTURE)
        lua.execute("""
cn.busy=true;shared.NativeFacts.Capacity(0,{3});drain();cn.busy=false
dirty()
local run=cn.AcceptFact
cn.AcceptFact=function(scope)
 cn.AcceptFact=run
 cities[3].historyUnknown=true
 local ok,reason=run(scope)
 cities[3].historyUnknown=nil
 assert(ok and not scope.coverageConfirmed)
 return ok,reason
end
confirm()
assert(amount(cities[2])==2 and cn.errors['0:2']=='HISTORY_UNKNOWN')
assert(fc.retained==1 and fc.errors.Binding_CultureNetwork and not bindings.errors.CultureNetwork)
dirty();confirm()
assert(not cn.errors['0:2'] and fc.retained==0)
""")

    def test_other_city_failure_prevents_coverage_even_if_holder_was_visited(self):
        lua = cold_effect()
        lua.execute("""
local run=cn.AcceptFact
cn.AcceptFact=function(scope)
 cn.AcceptFact=run
 cities[3].historyUnknown=true
 local ok,reason=run(scope)
 cities[3].historyUnknown=nil
 seen=scope.coverage[5].token
 return ok,reason
end
confirm()
assert(seen=='CITY5' and cn.errors['0:2']:find('CN_COLD_SOURCE_PENDING'))
assert(amount(cities[3])==0 and amount(cities[4])==1)
assert(fc.retained==2 and fc.retainedScopes==2 and fc.retryReady==0)
dirty();confirm()
assert(fc.retained==0 and amount(cities[2])==2)
""")

    def test_missing_visit_and_invalidated_proof_do_not_clear_a_city(self):
        for mode in ('skip', 'invalidate'):
            with self.subTest(mode=mode):
                lua = cold_effect()
                lua.globals().mode = mode
                lua.execute("""
local run=cn.AcceptFact
cn.AcceptFact=function(scope)
 cn.AcceptFact=run
 if mode=='skip'then return true end
 local ok,reason=run(scope)
 fc.InvalidateCommitted(0,5,{'ACTIVE'})
 return ok,reason
end
publishRoutes()
assert(fc.retained==1 and fc.errors.Binding_CultureNetwork and fc.retryReady==0)
assert(net.TransactionCurrent(0)==(mode=='skip'))
dirty();confirm();assert(fc.retained==0 and amount(cities[2])==2)
""")

    def test_same_scope_arrival_during_confirmation_owns_the_next_publication(self):
        lua = cold_effect()
        lua.execute("""
local run=cn.AcceptFact;visits=0
cn.AcceptFact=function(scope)
 visits=visits+1
 local ok,reason=run(scope)
 if visits==1 then
  fc.Emit({owner=0,cityID=5,kinds={'D'},cause='NEXT_DISTRICT'})
 else
  assert(scope.changed[5])
 end
 return ok,reason
end
confirm()
assert(fc.pending==1 and visits==1 and fc.retained>0)
fixturePublication()
assert(visits==2 and fc.pending==0 and fc.retained==0)
""")

    def test_existing_proof_reconciles_real_effect_without_repeat(self):
        lua = cold_effect()
        lua.execute("""
confirm()
assert(amount(cities[3])==1 and amount(cities[4])==1 and fc.retained==0)
local writes=created+removed
for i=1,100 do fixturePublication()end
assert(fc.retained==0 and created+removed==writes)
""")

    def test_same_id_different_store_identity_keeps_the_old_duty(self):
        lua = cold_effect()
        lua.execute("""
cities[5].token='NEW5'
confirm()
assert(fc.retained==2 and fc.errors.Binding_CultureNetwork and fc.errors.Binding_ResearchChair and fc.retryReady==0)
assert(amount(cities[3])==1 and amount(cities[4])==1)
""")

    def test_valid_pending_is_a_result_an_exception_with_the_same_text_is_not(self):
        lua = session(CULTURE)
        lua.execute(r"""
dirty()
local scope={player=0,changed={[3]=true}}
local old=net.CurrentCultureBatch
net.CurrentCultureBatch=function()return nil,'NETWORK_REFRESH_PENDING'end
assert(cn.AcceptFact(scope))
net.CurrentCultureBatch=function()error('NETWORK_REFRESH_PENDING\nstack traceback:\n\t/Native.lua:851: in function',0)end
local done,why=cn.AcceptFact(scope)
assert(not done and why:find('NETWORK_REFRESH_PENDING') and why:find('stack traceback'))
-- A confirmed anchor loss still withdraws. It cannot hide the same failure.
cities[3].pillaged=true
local withdrawn,fault=cn.AcceptFact({player=0,city=3,switchOnly=true})
assert(amount(cities[3])==0 and not withdrawn and fault:find('NETWORK_REFRESH_PENDING'))
cities[3].pillaged=false
net.CurrentCultureBatch=old
confirm()
""")
