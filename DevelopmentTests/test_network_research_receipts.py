"""4A–4C. Actual network notification, research writers and reception costs in Lua 5.1.

Native routes, city facts, Campus depth, buildings, transport and other unrelated
owners are doubles. No settlement, native player timing or UI freshness claim.
"""
import unittest

from refactor_harness import Context, legacy_source_observation, measure
from test_network_reception_b580 import reception


RESEARCH = """
cities[1].active=4
cities[4].kind='RESEARCH';cities[4].active=4
routes='0,1,0,2,10;0,4,0,2,11;0,5,0,2,12;0,5,0,2,13'
routeN=4
"""

INDUSTRY = """
routes='0,3,0,2,10;0,5,0,2,11;0,1,0,2,12'
routeN=3
"""

CULTURE = """
cities[3].kind='CULTURE';complete(3,1);complete(4,2)
routes='0,4,0,2,10;0,3,0,2,11'
routeN=2
"""

ACTIONS = """
include('RuntimeCore')
P.Observe=SPCP0.Observe
P.RouteUnitRelevant=SPCP0.RouteUnitRelevant
include('UI/SafeAdapters')
include('UI/NetworkReceptionUI')
Locale={Lookup=function(key,...)return key..table.concat({...},',')end}
PlayerOperations={EXECUTE_SCRIPT=1}
local dispatched=0
local function deliver(pid,op,p)
 assert(op==1 and p.OnStart=='SPC_SetNetworkReception')
 dispatched=dispatched+1
 GameEvents[p.OnStart].Fire(pid,p)
 fixturePublication()
 assert(not rc.requestError,rc.requestError)
end
local ui=SPCNetworkReceptionUI.New(P,deliver,function()end,SPCSafeAdapters.NewViewObserver())
function click(id,want)
 local c=cities[id];local d={City=c,ProjectItems={{Type='OTHER'}}}
 ui.Items(d);local item=d.ProjectItems[2]
 assert(item and not item.Disabled and #d.ProjectItems==2)
 assert(item.Name==(want and 'LOC_SPC_NETWORK_ENABLE' or 'LOC_SPC_NETWORK_DISABLE'))
 if view(id).pending then assert(item.ToolTip:find('CHECKING'))end
 local before=dispatched
 assert(not ui.Before(c,item,false) and dispatched==before+1 and view(id).enabled==want)
end
function publishRoutes()
 -- The inherited fixture flushes inside Refresh and again after Receive.
 -- Model the one publication after the route operation returns.
 fixtureDrain=true
 send(routes,routeN)
 fixtureDrain=false
 fixturePublication()
end
function confirm()
 publishRoutes()
 assert(net.TransactionCurrent(0))
end
function dirty()
 fire('TradeRouteActivityChanged',0)
 assert(net.Input(0).effectAvailability=='PENDING' and not net.TransactionCurrent(0))
 assert(not pcall(net.CurrentCapitalSources,0,cities[5],'RESEARCH'))
end
function points(id)
 local c=cities[id];local n=0
 for i=0,SPCResearchExchange.Bits-1 do
  local key='BUILDING_SPC_RESEARCH_EXCHANGE_'..i
  if c.present[key] and not c.damage[key]then n=n+2^i end
 end
 return n
end
function expect5(enabled)
 local p=enabled and 4 or 2
 assert(view(5).enabled==enabled and cost(5)==(enabled and 1 or 0))
 assert(current(5,'RESEARCH')==enabled and guide(cities[5])==(enabled and 7 or 0))
 assert(stdValue(5)==14 and not current(5,'INDUSTRY'))
 for _,id in ipairs({1,4})do
  local s=shared.ResearchExchange.Summary(0,id)
  assert(points(id)==p and s.points==p and s.receivers==(enabled and 2 or 1))
 end
end
function researchErrors()
 local n=0
 for _,e in ipairs(shared.ErrorLog and shared.ErrorLog.entries or {})do
  if e.label:find('ResearchChair') or e.label:find('ResearchExchange')then n=n+e.count end
 end
 return n
end
function tracking()
 calls={}
 for _,name in ipairs({'ResearchChair','ResearchExchange'})do
  local writer=shared[name];local accept=writer.AcceptFact
  writer.AcceptFact=function(scope,...)
   calls[#calls+1]=name..':'..tostring(scope.player)..':'..tostring(scope.city)
   return accept(scope,...)
  end
 end
end
function trackResearchWork()
 local current
 reads,visits=0,0
 local token=shared.CityProgressionStore.ReferenceToken
 shared.CityProgressionStore.ReferenceToken=function(c)
  if current then reads=reads+1 end
  return token(c)
 end
 local count=P.Count
 P.Count=function(k,...)
  if current and k=='city_scan' then visits=visits+1 end
  return count(k,...)
 end
 for _,name in ipairs({'ResearchChair','ResearchExchange'})do
  local accept=shared[name].AcceptFact
  shared[name].AcceptFact=function(...)
   current=name;local ok=accept(...);current=nil;return ok
  end
 end
end
function ownerCalls()
 assert(table.concat(calls,',')=='ResearchChair:0:nil,ResearchExchange:0:nil',table.concat(calls,','))
end
"""


def session(setup=RESEARCH, *, cold=False):
    with legacy_source_observation():
        lua = reception(False, exchange=True)
        lua.execute(ACTIONS + setup)
        if not cold:
            lua.execute("confirm();fire('LoadScreenClose');assert(fc.retained==0)")
    return lua


def reload_city_state(source, setup):
    """A fresh VM restores only saved choices, physical buildings and fixture facts."""
    restored = session(setup, cold=True)
    for table in ['properties'] + [f'cities[{i}].{field}' for i in range(1, 6)
                                   for field in ('present', 'locations', 'damage')]:
        dest = restored.eval(table)
        for key, value in source.eval(table).items():
            dest[key] = value
    restored.execute("fire('LoadScreenClose');assert(not net.TransactionCurrent(0))")
    return restored


class NetworkResearch(unittest.TestCase):
    def assert_settled(self, lua, code):
        self.assertEqual(lua.eval('fc.pending,fc.retryReady'), (0, 0))
        self.assertEqual(lua.eval("""fc.retained,fc.retainedScopes,
                     fc.errors.Binding_ResearchChair~=nil,fc.errors.Binding_ResearchExchange~=nil"""),
                         (0, 0, False, False), code)

    def test_same_turn_switch_and_free_access(self):
        lua = session()
        lua.execute("""
expect5(false)
click(5,true);expect5(true)
click(5,false);expect5(false)
click(5,true);expect5(true)
-- Sources at the same level already have Guidance. Free access adds no receiver.
click(1,true);click(4,true);expect5(true)
assert(not current(1,'RESEARCH') and not current(4,'RESEARCH'))
assert(guide(cities[1])==7 and guide(cities[4])==7 and guide(cities[2])==7)
assert(propertyWrites==5 and turn==1)
""")
        self.assert_settled(lua, 'NORMAL_SWITCH')

    def test_pure_wait_preserves_output_and_strict_barrier(self):
        lua = session()
        lua.execute("""
click(5,true);expect5(true)
local version=net.Input(0).inputVersion
local writes=created+removed
dirty();expect5(true)
assert(net.Input(0).inputVersion==version and created+removed==writes)
confirm();expect5(true)
assert(net.Input(0).inputVersion==version and created+removed==writes and propertyWrites==1)
""")
        self.assert_settled(lua, 'NORMAL_RENEWAL')

    def test_pure_wait_is_not_a_failed_research_delivery(self):
        lua = session()
        lua.execute("""
click(5,true);tracking()
before=researchErrors()
dirty();expect5(true)
""")
        self.assertEqual(lua.eval("researchErrors()-before,#calls,fc.retained,"
                                  "bindings.errors.ResearchChair~=nil,bindings.errors.ResearchExchange~=nil"),
                         (0, 0, 0, False, False), 'WAIT_REPORTED_AS_FAILURE')
        lua.execute("confirm();ownerCalls();expect5(true)")
        self.assert_settled(lua, 'SAME_VALUE_RENEWAL')

    def test_switch_off_then_same_routes_complete_both_writers(self):
        lua = session()
        lua.execute("""
click(5,true);expect5(true)
before=created+removed
dirty();click(5,false)
assert(view(5).pending and not view(5).enabled and not rc.Enabled(0,5,cities[5].token))
assert(not net.TransactionCurrent(0))
assert(fc.retained>=2)
""")
        held = lua.eval('cost(5),guide(cities[5]),points(1),points(4)')
        measure('4A_warm_during_wait', held)
        self.assertEqual(held, (1, 7, 4, 4), 'RESEARCH_COST_DROPPED_DURING_WAIT')
        lua.execute("""
assert(current(5,'RESEARCH') and created+removed==before)
tracking();confirm();ownerCalls();expect5(false)
assert(not view(5).pending and propertyWrites==2)
local writes=created+removed
for i=1,5 do turn=turn+1;fire('PlayerTurnActivated',0) end
assert(created+removed==writes);expect5(false)
""")
        self.assert_settled(lua, 'OFF_RECEIPTS_RETAINED')

    def test_switch_on_waits_for_proof_then_completes(self):
        lua = session()
        lua.execute("""
dirty();click(5,true)
assert(not net.TransactionCurrent(0) and cost(5)==0 and guide(cities[5])==0)
assert(points(1)==2 and points(4)==2)
tracking();confirm();ownerCalls();expect5(true)
""")
        self.assert_settled(lua, 'ON_RECEIPTS_RETAINED')

    def test_repeated_same_turn_changes_do_not_multiply_work(self):
        lua = session()
        lua.execute("""
click(5,true);local before=created+removed
dirty();click(5,false);click(5,true);click(1,true);click(4,true)
assert(current(5,'RESEARCH') and cost(5)==1 and created+removed==before)
tracking();confirm();ownerCalls();expect5(true)
assert(propertyWrites==5 and turn==1)
local writes=created+removed
for i=1,100 do fixturePublication() end
assert(#calls==2 and created+removed==writes)
""")
        self.assert_settled(lua, 'MULTI_CITY_RECEIPTS_RETAINED')

    def test_source_downgrade_uses_remaining_source(self):
        lua = session()
        lua.execute("""
click(5,true);expect5(true);dirty()
-- Same reference as Store.publishFact for a committed role change.
cities[1].active=0
fc.Emit({owner=0,cityID=1,reference='0:1:1:10:CITY1',kinds={'ACTIVE'},cause='CAPACITY_CHANGED'})
drain()
assert(points(1)==0 and not net.TransactionCurrent(0))
tracking();confirm();ownerCalls()
assert(points(1)==0 and points(4)==4 and guide(cities[5])==7 and current(5,'RESEARCH'))
assert(guide(cities[1])==0 and propertyWrites==1)
""")
        self.assert_settled(lua, 'SOURCE_RECEIPTS_RETAINED')

    def test_district_change_during_wait_remains_deliverable(self):
        lua = session()
        lua.execute("""
click(5,true);dirty()
local read=shared.DistrictCompleteness.ReadFacts
shared.DistrictCompleteness.ReadFacts=function(pid,c,...)
 local result=read(pid,c,...)
 if c.id==5 then result.value.domains.DISTRICT_CAMPUS.value=2 end
 return result
end
fc.Emit({owner=0,cityID=5,kinds={'D'},cause='DISTRICT_FACTS_DIRTY'})
drain()
assert(not net.TransactionCurrent(0) and points(1)==4 and points(4)==4)
tracking();confirm();ownerCalls()
assert(points(1)==3 and points(4)==3 and guide(cities[5])==7 and cost(5)==1)
""")
        self.assert_settled(lua, 'DISTRICT_RECEIPTS_RETAINED')

    def test_duplicate_paths_and_last_route_loss(self):
        lua = session()
        lua.execute("""
click(5,true);expect5(true)
units[12]=nil;fire('UnitRemovedFromMap',0,12)
expect5(true)
units[13]=nil;fire('UnitRemovedFromMap',0,13)
assert(not net.TransactionCurrent(0))
routes='0,1,0,2,10;0,4,0,2,11';routeN=2;confirm()
assert(view(5).enabled and cost(5)==0 and not current(5,'RESEARCH'))
assert(guide(cities[5])==0 and points(1)==2 and points(4)==2 and stdValue(5)==14)
""")
        self.assert_settled(lua, 'ROUTE_LOSS')

    def test_cold_load_mixed_outputs_and_no_replay(self):
        for setup, expected in [(INDUSTRY, (2, 3, 14, 0)), (CULTURE, (1, 0, 0, 2))]:
            with self.subTest(setup=setup):
                src = session(setup)
                src.execute('click(3,true)')
                check = 'cost(3),guide(cities[3]),stdValue(3),amount(cities[3])'
                self.assertEqual(src.eval(check), expected)
                lua = reload_city_state(src, setup)
                self.assertEqual(lua.eval(check), expected)
                lua.execute("assert(view(3).pending and view(3).enabled);confirm()")
                self.assertEqual(lua.eval(check), expected)
                self.assertEqual(lua.eval('created+removed,propertyWrites'), (0, 0))
                self.assert_settled(lua, 'COLD_RESTORED')

    def test_cold_switch_off_keeps_independent_local_effects(self):
        for label, setup, held, final in [('industry', INDUSTRY, (2, 3, 14, 0), (0, 0, 12, 0)),
                                         ('culture', CULTURE, (1, 0, 0, 2), (0, 0, 0, 1))]:
            with self.subTest(domain=label):
                src = session(setup)
                src.execute('click(3,true)')
                lua = reload_city_state(src, setup)
                lua.execute("click(3,false);assert(not net.TransactionCurrent(0) and propertyWrites==1)")
                values = 'cost(3),guide(cities[3]),stdValue(3),amount(cities[3])'
                during = lua.eval(values)
                measure('4A_cold_during_wait_' + label, during)
                self.assertEqual(during, held, 'RESTORED_COST_DROPPED_DURING_WAIT')
                lua.execute("""
assert(view(3).pending and not view(3).enabled and created+removed==0)
confirm();assert(not view(3).pending and not view(3).enabled and propertyWrites==1)
""")
                self.assertEqual(lua.eval(values), final)
                self.assert_settled(lua, 'COLD_OFF')

    def test_confirmed_topology_allows_close_with_pending_culture_preview(self):
        lua = session(CULTURE)
        lua.execute("""
click(3,true)
cities[4].historyUnknown=true;historyFact(4,'INSIGHTS');drain()
local plan=net.ReceptionPlan(0,cities[3])
assert(plan.available and plan.pending.CULTURE and view(3).pending)
assert(current(3,'CULTURE') and amount(cities[3])==2)
click(3,false)
assert(not current(3,'CULTURE') and cost(3)==0 and amount(cities[3])==1)
local writes=created+removed
cities[4].historyUnknown=nil;historyFact(4,'INSIGHTS');drain()
assert(not view(3).pending and created+removed==writes and propertyWrites==2)
""")
        self.assert_settled(lua, 'CONTENT_ONLY_WAIT')

    def test_confirmed_route_loss_after_pending_close(self):
        lua = session(CULTURE)
        lua.execute("""
click(3,true);dirty();click(3,false)
assert(current(3,'CULTURE') and amount(cities[3])==2)
units[10]=nil;net.CheckEvidence(false);drain()
assert(net.Input(0).continuityOnly and not net.TransactionCurrent(0))
assert(not current(3,'CULTURE') and cost(3)==0 and amount(cities[3])==1)
local writes=created+removed
routes='0,3,0,2,11';routeN=1;confirm()
assert(created+removed==writes and propertyWrites==2 and not view(3).pending)
""")
        self.assert_settled(lua, 'CONFIRMED_LOSS_AFTER_CLOSE')

    def test_reused_city_id_cannot_complete_the_old_switch(self):
        lua = session()
        lua.execute("""
click(5,true);dirty();click(5,false)
-- Inject a change of city incarnation, without its separate exit handler.
cities[5].token='REPLACEMENT'
tracking();confirm();ownerCalls()
assert(fc.retained==2 and fc.retainedScopes==1 and fc.retryReady==0)
assert(fc.errors.Binding_ResearchChair and fc.errors.Binding_ResearchExchange)
""")

    def test_cold_capacity_change_before_first_route_proof(self):
        lua = session(cold=True)
        lua.execute("""
fire('LoadScreenClose')
assert(not net.TransactionCurrent(0))
shared.NativeFacts.Capacity(0,{5});drain()
assert(fc.errors.Binding_ResearchChair and fc.errors.Binding_ResearchExchange)
tracking();confirm();ownerCalls();expect5(false)
assert(fc.pending==0 and fc.retryReady==0 and propertyWrites==0)
""")
        # This change also reaches CultureNetwork. Its independent duty is outside 4B.
        self.assertEqual(lua.eval("fc.errors.Binding_ResearchChair,fc.errors.Binding_ResearchExchange"),
                         (None, None), 'COLD_CAPACITY_RESEARCH_RECEIPTS')

    def test_cold_capacity_change_keeps_original_holder(self):
        lua = session(cold=True)
        lua.execute("""
fire('LoadScreenClose')
shared.NativeFacts.Capacity(0,{5});drain()
assert(fc.errors.Binding_ResearchChair and fc.errors.Binding_ResearchExchange)
cities[5].token='REPLACEMENT'
tracking();confirm();ownerCalls()
assert(fc.errors.Binding_ResearchChair and fc.errors.Binding_ResearchExchange)
assert(fc.retryReady==0 and fc.pending==0)
""")

    def test_district_notice_without_reference_keeps_the_original_holder(self):
        lua = session()
        lua.execute("""
dirty()
fc.Emit({owner=0,cityID=5,kinds={'D'},cause='DISTRICT_FACTS_DIRTY'})
drain()
-- The original Store holder matters even for an id-only D event.
cities[5].token='REPLACEMENT'
tracking();confirm();ownerCalls()
assert(fc.retained==2 and fc.retainedScopes==1 and fc.retryReady==0)
assert(fc.errors.Binding_ResearchChair and fc.errors.Binding_ResearchExchange)
""")

    def test_failed_store_locator_keeps_the_cause_and_other_city_runs(self):
        lua = session()
        lua.execute("""
dirty();tracking()
local token=shared.CityProgressionStore.ReferenceToken
shared.CityProgressionStore.ReferenceToken=function(c)
 if c.id==5 then error('STORE_REFERENCE_NOT_READY')end
 return token(c)
end
local function district(id)
 fc.Emit({owner=0,cityID=id,kinds={'D'},cause='DISTRICT_FACTS_DIRTY'})
end
district(5);district(3);drain()
assert(table.concat(calls,',')==
 'ResearchChair:0:5,ResearchChair:0:3,ResearchExchange:0:5,ResearchExchange:0:3')
assert(fc.retained==4 and fc.retainedScopes==2 and fc.retryReady==0)
for _,name in ipairs({'ResearchChair','ResearchExchange'})do
 assert(bindings.errors[name]:find('STORE_REFERENCE_NOT_READY'),bindings.errors[name])
end
shared.CityProgressionStore.ReferenceToken=token
trackResearchWork();calls={};confirm();ownerCalls()
assert(reads==2,reads) -- No identity to compare for city 5.
assert(fc.retained==2 and fc.retainedScopes==1 and fc.retryReady==0)
assert(fc.errors.Binding_ResearchChair and fc.errors.Binding_ResearchExchange)
-- Only a real change to the unlocated city can now complete its own work.
district(5);drain();expect5(false)
""")
        self.assert_settled(lua, 'STORE_LOCATOR_ISOLATION')

    def test_unrelated_reference_remains_held(self):
        lua = session()
        lua.execute("""
dirty()
fc.Emit({owner=0,cityID=5,reference='0:5:5:10:FORMER',kinds={'D'},cause='DISTRICT_FACTS_DIRTY'})
drain()
tracking();confirm();ownerCalls()
assert(fc.retained==2 and fc.retainedScopes==1 and fc.retryReady==0)
assert(fc.errors.Binding_ResearchChair and fc.errors.Binding_ResearchExchange)
""")

    def test_mixed_wait_and_real_change_reach_both_writers(self):
        lua = session()
        lua.execute("""
click(5,true);dirty();click(5,false)
fc.Emit({owner=0,kinds={'D'},cause='DISTRICT_FACTS_DIRTY'})
fc.Emit({owner=0,kinds={'NETWORK'},cause='NETWORK_PROOF_PENDING'})
tracking();drain();ownerCalls()
assert(fc.retained==4 and fc.retainedScopes==2 and fc.retryReady==0)
calls={};confirm();ownerCalls();expect5(false)
""")
        self.assert_settled(lua, 'REAL_DIRTY_WITH_PENDING')

    def test_one_visit_matches_only_the_current_store_reference(self):
        lua = session()
        lua.execute("""
dirty()
local refs={'0:5:5:10:FORMER','0:5:5:10:CITY5','0:5:4:10:CITY5'}
for _,ref in ipairs(refs)do
 fc.Emit({owner=0,cityID=5,reference=ref,kinds={'D'},cause='DISTRICT_FACTS_DIRTY'})
end
drain()
assert(fc.retained==6 and fc.retainedScopes==3)
trackResearchWork();tracking();confirm();ownerCalls()
assert(visits==10 and reads==2 and fc.retained==4 and fc.retainedScopes==2)
for _,name in ipairs({'ResearchChair','ResearchExchange'})do
 assert(not bindings.Wake(name,'CHECK',1,{player=0,city=5,reference=refs[2]}))
end
assert(fc.retryReady==0 and fc.errors.Binding_ResearchChair and fc.errors.Binding_ResearchExchange)
""")

    def test_confirmed_campus_loss_still_withdraws_during_wait(self):
        lua = session()
        lua.execute("""
click(5,true);dirty();cities[5].noCampus=true
local function change()
 fc.Emit({owner=0,cityID=5,kinds={'D'},cause='DISTRICT_FACTS_DIRTY'});drain()
end
change()
assert(guide(cities[5])==0 and not net.TransactionCurrent(0))
assert(fc.retained==1 and not fc.errors.Binding_ResearchChair and fc.errors.Binding_ResearchExchange)
confirm()
assert(guide(cities[5])==0 and fc.retained==0)
cities[5].noCampus=nil;change();expect5(true)
""")
        self.assert_settled(lua, 'CONFIRMED_CAMPUS_CHANGE')

    def test_reception_wait_has_an_explicit_reason_and_no_failed_delivery(self):
        lua = session(cold=True)
        lua.execute("""
fire('LoadScreenClose')
local cold=net.ReceptionPlan(0,cities[5])
assert(not cold.available and cold.reason=='NETWORK_REFRESH_PENDING')
assert(view(5).pending and not rc.errors[0][5])
confirm();click(5,true);expect5(true)
fc.InvalidateCommitted(0,1,{'ACTIVE'})
local stale=net.ReceptionPlan(0,cities[5])
assert(not stale.available and stale.reason=='NETWORK_FACTS_PENDING')
local writes=created+removed
assert(rc.AcceptFact({player=0,city=5}))
assert(view(5).pending and current(5,'RESEARCH') and not rc.errors[0][5])
assert(created+removed==writes)
dirty();confirm();expect5(true)
""")
        self.assert_settled(lua, 'EXPECTED_RECEPTION_WAIT')

    def test_broken_derived_view_fails_only_the_cost_delivery(self):
        lua = session()
        lua.execute("""
click(5,true);expect5(true)
local accept=rc.AcceptFact
rc.AcceptFact=function(scope)
 -- Break the real cache invariant for one recipient only. No native timing claim.
 assert(scope.city==5 and net.TransactionCurrent(0))
 local b=net.players[0];local old=b.derivedFor;b.derivedFor=nil
 local accepted=accept(scope)
 b.derivedFor=old;rc.AcceptFact=accept
 return accepted
end
switch(5,0)
assert(net.TransactionCurrent(0) and not rc.Enabled(0,5,cities[5].token))
assert(guide(cities[5])==0 and points(1)==2 and points(4)==2)
assert(current(5,'RESEARCH') and not rc.busy and propertyWrites==2)
""")
        self.assertIn('NETWORK_DERIVED_VIEW_UNAVAILABLE', lua.eval('rc.errors[0][5]') or '')
        lua.execute("""
assert(fc.retained==1 and fc.errors.Binding_NetworkReception and fc.retryReady==0)
assert(not fc.errors.Binding_ResearchChair and not fc.errors.Binding_ResearchExchange)
local writes=created+removed
for i=1,5 do fixturePublication()end
assert(fc.retained==1 and created+removed==writes)
-- Exercise the existing exact wake. No automatic retry is introduced.
assert(bindings.Wake('NetworkReception','TEST_CORRECTED_VIEW',1,{player=0,city=5}))
drain();expect5(false)
assert(not rc.errors[0][5] and not fc.errors.Binding_NetworkReception)
assert(created+removed==writes+1 and propertyWrites==2)
""")
        self.assert_settled(lua, 'RECEPTION_FAILURE_HIDDEN')

    def test_mixed_industry_facts_allow_completed_research_only(self):
        lua = session()
        lua.execute("""
click(5,true);dirty();click(5,false)
assert(fc.retained==2 and fc.retainedScopes==1 and fc.retryReady==0)
assert(fc.errors.Binding_ResearchChair and fc.errors.Binding_ResearchExchange)
local active=cities[3].active;cities[3].active=nil
trackResearchWork();tracking();publishRoutes();ownerCalls()
local input=net.Input(0)
assert(input.effectAvailability=='AVAILABLE' and input.availability=='NEEDS_REVALIDATION')
assert(cities[3].kind=='INDUSTRY' and input.provenance[3].status=='RETAINED')
assert(not net.TransactionCurrent(0) and not pcall(net.CurrentCapitalSources,0,cities[5],'RESEARCH'))
expect5(false)
assert(visits==10 and reads==2)
assert(fc.retained==0 and fc.retainedScopes==0 and fc.retryReady==0)
assert(not fc.errors.Binding_ResearchChair and not fc.errors.Binding_ResearchExchange)
local writes=created+removed
cities[3].active=active
calls={};confirm();ownerCalls();expect5(false)
assert(created+removed==writes and reads==2)
""")
        self.assert_settled(lua, 'COMPLETE_AFTER_PARTIAL_PROOF')

    def test_same_district_work_before_and_after_mixed_publication(self):
        lua = session()
        lua.execute("""
local function district()
 fc.Emit({owner=0,cityID=5,kinds={'D'},cause='DISTRICT_FACTS_DIRTY'});drain()
end
dirty();district()
assert(fc.retained==2)
local active=cities[3].active;cities[3].active=nil
trackResearchWork();tracking();publishRoutes();ownerCalls()
assert(visits==10 and reads==2 and fc.retained==0)
local revision=net.ProofRevision(0);local writes=created+removed
calls={};district()
assert(table.concat(calls,',')=='ResearchChair:0:5,ResearchExchange:0:5')
assert(net.ProofRevision(0)==revision and not net.TransactionCurrent(0))
assert(fc.retained==0 and reads==2 and created+removed==writes)
cities[3].active=active;confirm();expect5(false)
""")
        self.assert_settled(lua, 'MIXED_DISTRICT_DELIVERY')

    def test_mixed_research_facts_keep_failed_exchange_work(self):
        lua = session()
        lua.execute("""
click(5,true);dirty();click(5,false)
local active=cities[1].active;cities[1].active=nil
tracking();publishRoutes();ownerCalls()
assert(net.Input(0).effectAvailability=='AVAILABLE' and not net.TransactionCurrent(0))
assert(shared.ResearchExchange.errors[0][1]:find('EXCHANGE_ACTIVE_UNKNOWN'))
assert(guide(cities[5])==0 and points(1)==4 and points(4)==2)
assert(fc.errors.Binding_ResearchExchange and not fc.errors.Binding_ResearchChair)
assert(fc.retained==2 and fc.retainedScopes==2 and fc.retryReady==0)
cities[1].active=active;calls={};confirm();ownerCalls();expect5(false)
""")
        self.assert_settled(lua, 'FAILED_EXCHANGE_NEEDS_ITS_OWN_PROOF')

    def test_negative_route_evidence_does_not_close_held_research(self):
        lua = session()
        lua.execute("""
click(5,true);dirty()
fc.Emit({owner=0,cityID=5,kinds={'D'},cause='DISTRICT_FACTS_DIRTY'});drain()
assert(fc.retained==2 and fc.retainedScopes==1)
units[12]=nil;units[13]=nil;net.CheckEvidence(false);drain()
assert(net.Input(0).effectAvailability=='RETAINED_NEGATIVE' and not net.TransactionCurrent(0))
assert(not net.CoversEffectPublication(0,net.epoch,net.ProofRevision(0)))
assert(view(5).enabled and cost(5)==0 and not current(5,'RESEARCH'))
assert(guide(cities[5])==7 and points(1)==4 and points(4)==4)
assert(fc.retained==4 and fc.retainedScopes==2 and fc.retryReady==0)
assert(fc.errors.Binding_ResearchChair and fc.errors.Binding_ResearchExchange)
routes='0,1,0,2,10;0,4,0,2,11';routeN=2;confirm()
assert(guide(cities[5])==0 and points(1)==2 and points(4)==2 and cost(5)==0)
""")
        self.assert_settled(lua, 'NEGATIVE_ONLY_PROOF')

    def test_success_without_city_visit_is_not_coverage(self):
        lua = session()
        lua.execute("""
click(5,true);dirty();click(5,false)
local accept=chair.AcceptFact
chair.AcceptFact=function()return true end
confirm()
assert(guide(cities[5])==7 and points(1)==2 and points(4)==2)
assert(fc.retained==1 and fc.retainedScopes==1 and fc.retryReady==0)
assert(fc.errors.Binding_ResearchChair and not fc.errors.Binding_ResearchExchange)
chair.AcceptFact=accept
dirty();confirm();expect5(false)
""")
        self.assert_settled(lua, 'UNVISITED_CITY')

    def test_invalidated_generation_during_success_does_not_cover(self):
        lua = session()
        lua.execute("""
click(5,true);dirty();click(5,false)
local accept=chair.AcceptFact
chair.AcceptFact=function(scope,...)
 local ok=accept(scope,...)
 assert(ok)
 fc.InvalidateCommitted(0,1,{'ACTIVE'})
 chair.AcceptFact=accept
 return ok
end
publishRoutes()
assert(guide(cities[5])==0 and not net.TransactionCurrent(0))
assert(fc.errors.Binding_ResearchChair and fc.errors.Binding_ResearchExchange)
assert(fc.retainedScopes==2 and fc.retryReady==0)
dirty();confirm();expect5(false)
""")
        self.assert_settled(lua, 'GENERATION_CHANGED_DURING_SUCCESS')

    def test_failed_native_removal_isolated_from_exchange(self):
        lua = session()
        lua.execute("""
click(5,true);dirty();click(5,false)
local remove=P.RemoveBuilding
P.RemoveBuilding=function(b,id,...)
 if id:find('SPC_RESEARCH_CHAIR')then return end
 return remove(b,id,...)
end
tracking();confirm();ownerCalls()
assert(points(1)==2 and points(4)==2 and guide(cities[5])==7)
assert(chair.errors[0][5]:find('CHAIR_REMOVE_FAILED') and fc.errors.Binding_ResearchChair)
local writes=created+removed
for i=1,100 do fixturePublication()end
assert(#calls==2 and created+removed==writes and fc.retryReady==0)
P.RemoveBuilding=remove
""")
        self.assertEqual(lua.eval('fc.retained,fc.errors.Binding_ResearchExchange==nil'),
                         (2, True), 'SUCCESSFUL_SIBLING_RETAINED')
        lua.execute("dirty();confirm();expect5(false)")
        self.assert_settled(lua, 'RECOVERED_NATIVE_FAILURE')

    def test_new_city_change_during_owner_audit_runs_next(self):
        lua = session()
        lua.execute("""
click(5,true);dirty();click(5,false)
tracking()
local accept=chair.AcceptFact
local injected=false
chair.AcceptFact=function(scope,...)
 local ok=accept(scope,...)
 if ok and not injected and not scope.city then
  injected=true
  fc.Emit({owner=0,cityID=5,kinds={'D'},cause='DISTRICT_FACTS_DIRTY'})
 end
 return ok
end
confirm()
assert(injected and fc.pending==1)
ownerCalls()
drain()
assert(table.concat(calls,',')==
 'ResearchChair:0:nil,ResearchExchange:0:nil,ResearchChair:0:5,ResearchExchange:0:5')
expect5(false)
""")
        self.assert_settled(lua, 'REENTRANT_CITY_CHANGE')

    def test_identity_reads_only_for_held_cities_no_second_traversal(self):
        observed = {}
        for held, setup in [(0, "click(5,true);click(1,true);click(4,true);dirty()"),
                            (1, "dirty();click(5,true)"),
                            (3, "dirty();click(5,true);click(1,true);click(4,true)")]:
            lua = session()
            lua.execute(setup + """
trackResearchWork()
tracking();confirm();ownerCalls();expect5(true)
""")
            observed[str(held)] = lua.eval("visits,reads")
            self.assertEqual(observed[str(held)], (10, 2 * held))
            self.assert_settled(lua, 'RENEWAL_WORK')
        measure('4B_research_city_visits_and_token_reads', observed)


def ordered_registry():
    ctx = Context('Ordered city coverage')
    ctx.load('FactChanges')
    ctx.execute("""
fc=SPCFactChanges.New(shared)
function listen(name,accept)
 fc.RegisterConsumer(name,accept,{kinds={'NETWORK','D'},delivery='RESPONSIBILITY',
  ordered=true,coverOn='NETWORK_PROOF_PUBLISHED'})
end
function change(pid,id)
 return fc.Emit({owner=pid,cityID=id,reference=pid..':'..id,kinds={'D'},cause='DISTRICT_FACTS_DIRTY'})
end
function renew(pid)
 return fc.Emit({owner=pid,kinds={'NETWORK'},cause='NETWORK_PROOF_PUBLISHED'})
end
""")
    return ctx


class OrderedCoverage(unittest.TestCase):
    """Injected registry contracts. These are bounds and isolation checks only."""

    def test_capacity_by_player_consumer_and_held_reference(self):
        lua = ordered_registry()
        lua.execute("""
local owners,claims=0,0
listen('First',function(e,resolve,held)
 if e.city then return false end
 owners=owners+1
 for id,group in pairs(held)do
  assert(#group==1 and group[1].reference==e.player..':'..id)
  group[1].covered=(id~=1);claims=claims+1
 end
 resolve(fc.Receipt(e,'REGISTERED'))
end)
listen('Second',function(e,resolve,held)
 if e.city then return false end
 for id,group in pairs(held)do
  assert(#group==1 and not group[1].covered)
  group[1].covered=true
 end
 -- The consumer has no new duty. This cannot complete the older cities.
 return fc.Receipt(e,'IRRELEVANT','NO_WORK')
end)
for pid=0,31 do for id=1,63 do change(pid,id)end end
fc.Flush()
assert(fc.retained==4032 and fc.retainedScopes==2016 and fc.retryReady==0)
for pid=0,31 do renew(pid)end
assert(fc.retained==4096 and fc.retainedScopes==2048 and not fc.HasScopeCapacity())
local ok,why=pcall(renew,32)
assert(not ok and tostring(why):find('FACT_DELIVERY_SCOPE_LIMIT'))
fc.Flush()
assert(owners==32 and claims==2016 and fc.pending==0 and fc.retryReady==0)
assert(fc.retained==2048 and fc.retainedScopes==2016 and fc.HasScopeCapacity())
assert(not fc.WakeConsumer('First','CHECK',1,{player=0,city=2}))
assert(fc.WakeConsumer('First','CHECK',1,{player=0,city=1}))
assert(fc.WakeConsumer('Second','CHECK',1,{player=0,city=2}))
assert(fc.retryReady==2)
fc.Close()
assert(fc.retained==0 and fc.retainedScopes==0 and fc.retryReady==0)
""")
        measure('4B_coverage_at_scope_limit', {'owners': 32, 'city_scopes': 2016,
                                               'peak_scopes': 2048, 'peak_receipts': 4096})

    def test_wrong_ack_replacement_and_armed_counters(self):
        lua = ordered_registry()
        lua.execute("""
local finish,ack
listen('Reader',function(e,resolve,held)
 if e.city then return false end
 for _,group in pairs(held)do group[1].covered=true end
 finish=resolve;ack=fc.Receipt(e,'REGISTERED')
 return true
end)
change(0,5);change(1,5);fc.Flush()
renew(0);fc.Flush()
ack.ticket=ack.ticket+1;finish(ack)
assert(fc.retained==3 and fc.retainedScopes==3)
renew(0);fc.Flush()
local stale,old=finish,ack
renew(0);stale(old) -- Another proof superseded the unresolved owner.
assert(fc.retained==3 and fc.pending==1)
fc.Flush()
change(0,5);finish(ack) -- The matching city has also been superseded.
assert(fc.retained==2 and fc.pending==1 and fc.errors.Reader)
fc.Flush();renew(0);fc.Flush()
assert(fc.WakeConsumer('Reader','CHECK',1,{player=0,city=5}) and fc.retryReady==1)
finish(ack)
assert(fc.retained==1 and fc.retainedScopes==1 and fc.retryReady==0 and fc.errors.Reader)
assert(not fc.Flush())
renew(1);fc.Flush();finish(ack)
assert(fc.retained==0 and fc.retainedScopes==0 and fc.retryReady==0 and not fc.errors.Reader)
""")
