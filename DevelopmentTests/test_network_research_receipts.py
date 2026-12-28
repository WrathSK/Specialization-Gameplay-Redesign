"""4A–4E. Actual network notification, research writers and reception costs in Lua 5.1.

Native routes, city facts, Campus depth, buildings, transport and other unrelated
owners are doubles. No settlement, native player timing or UI freshness claim.
"""
import itertools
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

MIXED = """
cities[1].active=4;complete(4,1)
routes='0,1,0,2,10;0,3,0,2,11;0,4,0,2,12;0,5,0,2,13'
routeN=4
"""

DEPTH = """
depths={}
local read=shared.DistrictCompleteness.ReadFacts
shared.DistrictCompleteness.ReadFacts=function(pid,c,...)
 local r=read(pid,c,...)
 if depths[c.id] then r.value.domains.DISTRICT_CAMPUS.value=depths[c.id] end
 return r
end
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
-- Remove exactly these traders. Hold the complete UI sample until confirm().
-- The event and the ensuing bindings share one fixture publication.
function lose(...)
 local lost={};local keep={}
 for _,id in ipairs({...})do lost[id]=true;units[id]=nil end
 for row in routes:gmatch('[^;]+')do
  if not lost[tonumber(row:match('(%d+)$'))]then keep[#keep+1]=row end
 end
 routes=table.concat(keep,';');routeN=#keep;routeCount=routeN
 fixtureDrain=true;Events.UnitRemovedFromMap.Fire(0,(...));fixtureDrain=false
 fixturePublication()
 assert(net.Input(0).effectAvailability=='RETAINED_NEGATIVE' and not net.TransactionCurrent(0))
 assert(not net.CoversEffectPublication(0,net.epoch,net.ProofRevision(0)))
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


READ_FAILURES = """
-- A successful EffectiveFacts read always has an ACTIVE level. Interrupt one
-- read inside the chosen owner, leaving every other reader and delivery live.
local function publishWithReadFailures(id,failSample,failExchange)
 local ef=shared.EffectiveFacts
 local function interrupt(owner,method,cause)
  local fn=owner[method]
  owner[method]=function(...)
   owner[method]=fn
   local read=ef.Read
   ef.Read=function(pid,c)
    if c~=cities[id] then return read(pid,c) end
    ef.Read=read
    error(cause,0)
   end
   local result=fn(...)
   ef.Read=read
   return result
  end
 end
 if failSample then interrupt(SPCNetworkInput,'Capture','INJECTED_NETWORK_READ')end
 if failExchange then interrupt(shared.ResearchExchange,'AcceptFact','INJECTED_EXCHANGE_READ')end
 publishRoutes()
 ownerCalls()
 local input=net.Input(0)
 local proof=input.provenance[id]
 assert(input.effectAvailability=='AVAILABLE')
 assert(net.TransactionCurrent(0)==(not failSample))
 if failSample then
  assert(input.availability=='NEEDS_REVALIDATION')
  assert(proof.status=='RETAINED' and proof.readError=='INJECTED_NETWORK_READ')
 else
  assert(proof.status=='CONFIRMED' and not proof.readError)
 end
end
"""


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

    def test_research_links_use_source_levels_from_the_same_input(self):
        lua = session(RESEARCH + "cities[4].fail=true", cold=True)

        def check_batch(phase):
            batch, published = lua.eval('net.CurrentResearchBatch(0),net.players[0].input')
            self.assertEqual(batch.input.signature, published.signature, phase)
            for receiver, sources in batch.recipients.items():
                for source in sources:
                    with self.subTest(phase=phase, source=source, receiver=receiver):
                        row = published.cities[source]
                        self.assertIsNotNone(row)
                        self.assertEqual(row.specialization, 'RESEARCH')
                        self.assertGreaterEqual(row.active, 1)
                        self.assertEqual(batch.levels[source], row.active)
                        self.assertFalse(batch.levelUnknown[source])
            return batch

        lua.execute("publishRoutes();fire('LoadScreenClose')")
        cold = check_batch('no prior level')
        self.assertTrue(cold.levelUnknown[4])
        self.assertEqual(set(cold.recipients[2]), {1})

        lua.execute("cities[4].fail=false;cities[4].active=1;confirm();click(5,true)")
        enabled = check_batch('self, hub and opted-in receiver')
        self.assertTrue(enabled.recipients[4][4])
        self.assertEqual(set(enabled.recipients[5]), {1, 4})
        self.assertIsNone(enabled.levels[5])

        lua.execute("cities[4].fail=true;publishRoutes()")
        retained = check_batch('retained source')
        self.assertEqual(retained.input.provenance[4].status, 'RETAINED')
        self.assertEqual(retained.levels[4], 1)
        self.assertEqual(set(retained.recipients[5]), {1, 4})

        lua.execute("lose(10)")
        self.assertEqual(set(check_batch('other route lost').recipients[5]), {4})

        lua.execute("cities[4].fail=false;cities[4].active=0;confirm()")
        withdrawn = check_batch('confirmed zero')
        self.assertEqual(withdrawn.levels[4], 0)
        self.assertIsNone(withdrawn.recipients[5])
        self.assert_settled(lua, 'RESEARCH_SOURCE_LEVELS')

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
assert(cost(5)==0 and guide(cities[5])==0 and points(1)==2 and points(4)==2)
local writes=created+removed
routes='0,1,0,2,10;0,4,0,2,11';routeN=2;confirm()
assert(created+removed==writes)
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
        lua.execute(READ_FAILURES + """
click(5,true);dirty();click(5,false)
assert(fc.retained==2 and fc.retainedScopes==1 and fc.retryReady==0)
assert(fc.errors.Binding_ResearchChair and fc.errors.Binding_ResearchExchange)
assert(cities[3].kind=='INDUSTRY')
trackResearchWork();tracking();publishWithReadFailures(3,true,false)
assert(not pcall(net.CurrentCapitalSources,0,cities[5],'RESEARCH'))
expect5(false)
assert(visits==10 and reads==2)
assert(fc.retained==0 and fc.retainedScopes==0 and fc.retryReady==0)
assert(not fc.errors.Binding_ResearchChair and not fc.errors.Binding_ResearchExchange)
local writes=created+removed
calls={};confirm();ownerCalls();expect5(false)
assert(created+removed==writes and reads==2)
""")
        self.assert_settled(lua, 'COMPLETE_AFTER_PARTIAL_PROOF')

    def test_same_district_work_before_and_after_mixed_publication(self):
        lua = session()
        lua.execute(READ_FAILURES + """
local function district()
 fc.Emit({owner=0,cityID=5,kinds={'D'},cause='DISTRICT_FACTS_DIRTY'});drain()
end
dirty();district()
assert(fc.retained==2)
trackResearchWork();tracking();publishWithReadFailures(3,true,false)
assert(visits==10 and reads==2 and fc.retained==0)
local revision=net.ProofRevision(0);local writes=created+removed
calls={};district()
assert(table.concat(calls,',')=='ResearchChair:0:5,ResearchExchange:0:5')
assert(net.ProofRevision(0)==revision and not net.TransactionCurrent(0))
assert(fc.retained==0 and reads==2 and created+removed==writes)
confirm();expect5(false)
""")
        self.assert_settled(lua, 'MIXED_DISTRICT_DELIVERY')

    def check_exchange_delivery(self, *, fail_sample, fail_exchange):
        lua = session()
        lua.execute(READ_FAILURES + """
local failSample,failExchange=...
click(5,true);dirty();click(5,false)
tracking();publishWithReadFailures(1,failSample,failExchange)
assert(guide(cities[5])==0 and points(4)==2 and not fc.errors.Binding_ResearchChair)
if failExchange then
 assert(shared.ResearchExchange.errors[0][1]:find('INJECTED_EXCHANGE_READ',1,true))
 assert(points(1)==4 and fc.errors.Binding_ResearchExchange)
 assert(fc.retained==2 and fc.retainedScopes==2 and fc.retryReady==0)
else
 expect5(false)
 assert(not fc.errors.Binding_ResearchExchange)
 assert(fc.retained==0 and fc.retainedScopes==0 and fc.retryReady==0)
end
local writes=created+removed
calls={};fixturePublication()
assert(#calls==0 and created+removed==writes and fc.retained==(failExchange and 2 or 0))
-- Recover mixed availability directly. Start a new route event when the
-- network already has a confirmed sample.
if not failSample then dirty() end
calls={};confirm();ownerCalls();expect5(false)
assert(net.Input(0).provenance[1].status=='CONFIRMED')
assert(not shared.ResearchExchange.errors[0][1])
if not failExchange then assert(created+removed==writes)end
""", fail_sample, fail_exchange)
        self.assert_settled(lua, 'EXCHANGE_READ_INDEPENDENT_OF_NETWORK_SAMPLE')

    def test_mixed_research_facts_keep_failed_exchange_work(self):
        self.check_exchange_delivery(fail_sample=True, fail_exchange=True)

    def test_confirmed_sample_cannot_complete_failed_exchange_work(self):
        self.check_exchange_delivery(fail_sample=False, fail_exchange=True)

    def test_successful_exchange_read_completes_with_either_sample(self):
        for failed in (False, True):
            with self.subTest(fail_sample=failed):
                self.check_exchange_delivery(fail_sample=failed, fail_exchange=False)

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
assert(guide(cities[5])==0 and points(1)==2 and points(4)==2)
assert(fc.retained==4 and fc.retainedScopes==2 and fc.retryReady==0)
assert(fc.errors.Binding_ResearchChair and fc.errors.Binding_ResearchExchange)
routes='0,1,0,2,10;0,4,0,2,11';routeN=2;confirm()
assert(guide(cities[5])==0 and points(1)==2 and points(4)==2 and cost(5)==0)
""")
        self.assert_settled(lua, 'NEGATIVE_ONLY_PROOF')

    def test_unreadable_survivor_cannot_keep_a_disconnected_source(self):
        lua = session(RESEARCH + "cities[4].active=2")
        lua.execute("""
click(5,true)
local base=shared.CityProgressionStore.Base
cities[4].fail=true
shared.CityProgressionStore.Base=function(pid,c)
 if c.id==4 then error('BASE_UNAVAILABLE')end
 return base(pid,c)
end
lose(10)
local v=net.CurrentResearchBatch(0)
assert(v.rolesPending[5] and v.input.provenance[4].status=='RETAINED')
assert(v.recipients[5][4] and not v.recipients[5][1])
local s=chair.Summary(0,5)
assert(guide(cities[5])==3 and s.level==2 and #s.sources==1 and s.sources[1].city==4)
assert(points(1)==0 and current(5,'RESEARCH') and fc.retained>=2)
cities[4].fail=false;shared.CityProgressionStore.Base=base
local n=created+removed;confirm();assert(created+removed==n)
""")
        self.assert_settled(lua, 'RETAINED_SOURCE_WITH_INDEPENDENT_LOSS')

    def test_failed_tier_three_removal_cannot_become_tier_two(self):
        lua = session(RESEARCH + """
cities[4].active=2
local read=shared.DistrictCompleteness.ReadFacts
shared.DistrictCompleteness.ReadFacts=function(pid,c,...)
 local r=read(pid,c,...)
 for _,b in ipairs(r.value.districts[1].buildings)do
  if b.type=='BUILDING_RESEARCH_LAB'then b.tier=3 end
 end
 return r
end
""")
        lua.execute("""
click(5,true);assert(guide(cities[5])==6)
local remove=P.RemoveBuilding
P.RemoveBuilding=function(b,id,...)
 if id:find('BUILDING_RESEARCH_LAB_1',1,true)then return end
 return remove(b,id,...)
end
lose(10);P.RemoveBuilding=remove
local s=chair.Summary(0,5)
assert(guide(cities[5])==5 and s.total==6 and s.error:find('CHAIR_REMOVE_FAILED'))
-- A second loss still leaves the level II source connected.
lose(12);s=chair.Summary(0,5)
assert(guide(cities[5])==3 and s.level==2 and s.total==3 and not s.error)
local n=created+removed;confirm();assert(created+removed==n)
""")
        self.assert_settled(lua, 'INCOMPLETE_TIER_REMOVAL')

    def test_cold_research_cannot_split_an_unwitnessed_aggregate(self):
        old = session(MIXED)
        old.execute("click(3,true)")
        lua = reload_city_state(old, MIXED)
        lua.execute("""
assert(guide(cities[3])==7 and points(1)==4 and cost(3)==3 and created+removed==0)
-- The first route sample succeeds but neither writer can finish the
-- affected record. There is no applied breakdown in this new VM.
local read=shared.DistrictCompleteness.ReadFacts
shared.DistrictCompleteness.ReadFacts=function(pid,c,...)
 if c.id==3 then error('INJECTED_COLD_DEPTH')end
 return read(pid,c,...)
end
confirm();assert(fc.retained==2)
shared.DistrictCompleteness.ReadFacts=read;lose(11)
assert(guide(cities[3])==7 and points(1)==4 and fc.retained==2)
confirm();assert(guide(cities[3])==0 and points(1)==2)
""")
        self.assert_settled(lua, 'COLD_NO_DECOMPOSITION')

    def test_retained_depth_and_no_resampling_during_reduction(self):
        lua = session(MIXED)
        lua.execute("""
click(3,true);cities[2].fail=true
trackResearchWork();lose(12)
assert(net.Input(0).provenance[2].status=='RETAINED' and guide(cities[3])==7 and points(1)==4)
assert(visits==10 and reads==0)
-- The hub is still a receiver. Its live depth cannot be read during either loss.
lose(11)
local s=shared.ResearchExchange.Summary(0,1)
assert(s.sum==4 and s.receivers==1 and s.points==2 and not s.error)
assert(guide(cities[3])==0 and points(1)==2 and visits==20 and reads==0)
cities[2].fail=false;confirm()
""")
        self.assert_settled(lua, 'RETAINED_HUB')

    def test_no_new_guidance_target_during_reduction(self):
        lua = session(RESEARCH + """
cities[4].active=2
local read=shared.DistrictCompleteness.ReadFacts
shared.DistrictCompleteness.ReadFacts=function(pid,c,...)
 local facts=read(pid,c,...)
 if c.id==5 and not built then
  for _,b in ipairs(facts.value.districts[1].buildings)do
   if b.type=='BUILDING_UNIVERSITY'then b.complete=false end
  end
 end
 return facts
end
""")
        lua.execute("""
click(5,true);assert(guide(cities[5])==5)
dirty();built=true
fc.Emit({owner=0,cityID=5,kinds={'D'},cause='DISTRICT_FACTS_DIRTY'});drain()
lose(10);assert(guide(cities[5])==1 and chair.Summary(0,5).total==1)
confirm();assert(guide(cities[5])==3)
""")
        self.assert_settled(lua, 'NO_NEW_TARGET')

    def test_failed_exchange_reencoding_never_repairs_from_partial_evidence(self):
        lua = session(MIXED)
        lua.execute("""
click(3,true)
local x=shared.ResearchExchange
local create=P.CreateBuilding
P.CreateBuilding=function(c,id,...)
 if id:find('SPC_RESEARCH_EXCHANGE_',1,true)then return end
 return create(c,id,...)
end
lose(11);P.CreateBuilding=create
local s=x.Summary(0,1)
assert(points(1)==0 and s.points==4 and s.error:find('EXCHANGE_CREATE_FAILED'))
lose(12)
assert(points(1)==0 and x.Summary(0,1).error==s.error and fc.retained==2)
confirm();assert(points(1)==2 and not x.Summary(0,1).error)
""")
        self.assert_settled(lua, 'NO_PARTIAL_REPAIR')

    def test_holder_exit_drops_only_its_record(self):
        lua = session(MIXED)
        lua.execute("""
click(3,true)
local x=shared.ResearchExchange
local c=cities[1];c.owner=9
local loss={confirmed=true,origin={owner=0,cityID=1}}
exits.ResearchChair(c,loss,{},1);exits.ResearchExchange(c,loss,{},1)
assert(guide(c)==0 and points(1)==0)
assert(not chair.Summary(0,1).level and not x.Summary(0,1).points)
assert(chair.Summary(0,3).total==7)
cities[1]=nil;capitalID=2;lose(10)
assert(guide(cities[3])==0 and not current(3,'RESEARCH'))
confirm()
""")
        self.assert_settled(lua, 'EXACT_HOLDER_EXIT')

    def test_loss_sets_and_same_turn_orders(self):
        # 1, 4 and 5 contribute Research, Culture and Industry. City 3 also
        # supplies its local Industry. Hub 2 receives Research for free.
        ids = (10, 11, 12, 13)
        subsets = [s for size in range(1, 5) for s in itertools.combinations(ids, size)]
        orders = list(itertools.permutations(ids))
        for sequence in [(s,) for s in subsets] + [[(u,) for u in order] for order in orders]:
            with self.subTest(sequence=sequence):
                lua = session(MIXED)
                lua.execute("click(3,true);assert(cost(3)==3 and guide(cities[3])==7 and points(1)==4)")
                remaining = set(ids)
                for step in sequence:
                    remaining.difference_update(step)
                    lua.execute("lose(" + ','.join(map(str, step)) + ")")
                    r, c, i = ({11, src} <= remaining for src in (10, 12, 13))
                    self.assertEqual(lua.eval("""current(3,'RESEARCH'),current(3,'CULTURE'),current(3,'INDUSTRY'),
                        guide(cities[3]),points(1),amount(cities[3]),stdValue(3),fc.retained,fc.retryReady"""),
                        (r, c, i, 7*r, 2*(10 in remaining) + 2*r, int(c), 14 if i else 12, 2, 0))
                lua.execute("local n=created+removed;confirm();assert(created+removed==n and propertyWrites==1)")
                self.assert_settled(lua, 'ROUTE_SET_RECOVERY')
        measure('4E_route_losses', {'sets': len(subsets), 'orders': len(orders)})

    def test_independent_centers_and_equal_sources(self):
        lua = session("""
cities[1].active=4;capitalID=1
routes='0,1,0,2,10;0,3,0,2,11;0,3,0,1,12';routeN=3
""")
        lua.execute("""
click(3,true);lose(11)
assert(cost(3)==1 and guide(cities[3])==7 and points(1)==4)
lose(12);assert(cost(3)==0 and guide(cities[3])==0 and points(1)==2)
confirm()
""")
        self.assert_settled(lua, 'TWO_HUBS')
        lua = session()
        lua.execute("""
click(5,true);lose(10)
local s=chair.Summary(0,5)
assert(cost(5)==1 and guide(cities[5])==7 and #s.sources==1 and s.sources[1].city==4)
assert(points(1)==0 and points(4)==4)
lose(11);assert(guide(cities[5])==0 and points(4)==0 and cost(5)==0)
confirm()
""")
        self.assert_settled(lua, 'EQUAL_SOURCES')

    def test_lower_level_and_self_survive_without_granting_growth(self):
        lua = session(RESEARCH + "cities[4].active=2")
        lua.execute("""
click(5,true);dirty()
cities[4].active=4;shared.NativeFacts.Capacity(0,{4});fixturePublication()
lose(10)
assert(net.CurrentResearchBatch(0).levels[4]==4)
local s=chair.Summary(0,5)
assert(s.level==2 and s.total==3 and s.count==2 and #s.sources==1 and s.sources[1].city==4)
assert(guide(cities[5])==3 and cost(5)==1 and points(1)==0 and points(4)==0)
local n=created+removed
for i=1,100 do fixturePublication()end
assert(created+removed==n and fc.retryReady==0)
confirm();assert(guide(cities[5])==7 and points(4)==4)
""")
        self.assert_settled(lua, 'WITHHELD_INCREASE')
        lua = session(RESEARCH + "cities[1].active=2")
        lua.execute("""
click(1,true);assert(current(1,'RESEARCH') and guide(cities[1])==7)
lose(11);assert(not current(1,'RESEARCH') and guide(cities[1])==3 and points(4)==0)
assert(chair.Summary(0,1).sources[1].city==1)
confirm()
""")
        self.assert_settled(lua, 'SELF_SURVIVES')

    def test_previous_depth_not_current_depth_or_rounded_delta(self):
        # Only the old breakdown distinguishes the first two cases after the
        # forced growth. The last pair catches rounding each city separately.
        for a, b in ((2, 4), (4, 2), (3, 3)):
            with self.subTest(a=a, b=b):
                lua = session(MIXED + DEPTH + f"depths[2]={a};depths[3]={b}")
                lua.execute("""
click(3,true);assert(points(1)==3)
dirty();depths[2]=4
fc.Emit({owner=0,cityID=2,kinds={'D'},cause='DISTRICT_FACTS_DIRTY'});drain()
lose(11)
local s=shared.ResearchExchange.Summary(0,1)
assert(s.receivers==1 and s.points==points(1) and fc.retained==4)
""")
                self.assertEqual(lua.eval('shared.ResearchExchange.Summary(0,1).sum,points(1)'), (a, a//2))
                lua.execute("confirm();assert(points(1)==2)")
                self.assert_settled(lua, 'RECEIVER_DEPTH')

    def test_equal_points_still_replace_contributions(self):
        lua = session(MIXED + DEPTH + "depths[2]=4;depths[3]=1")
        lua.execute("""
click(3,true);assert(points(1)==2)
local x=shared.ResearchExchange;local before=x.changes
lose(11)
local s=x.Summary(0,1)
assert(points(1)==2 and s.receivers==1 and s.sum==4 and x.changes==before)
lose(10);assert(points(1)==0 and x.Summary(0,1).receivers==0)
confirm()
""")
        self.assert_settled(lua, 'UNCHANGED_NUMERIC_OUTPUT')

    def test_store_tokens_are_copied_and_a_replacement_is_not_a_survivor(self):
        lua = session(MIXED + """
-- Store resolves its token independently of the legacy native property.
cities[2].GetProperty=function()return nil end
shared.CityProgressionStore.ReferenceToken=function(c)return c.token end
""")
        lua.execute("""
click(3,true)
local v=net.CurrentResearchBatch(0);assert(v.tokens[2]=='CITY2')
v.tokens[2]='POISON';assert(net.CurrentResearchBatch(0).tokens[2]=='CITY2')
-- The route locator stays identical. Only the Store incarnation changes.
cities[2].token='NEW2';lose(11)
local now=net.CurrentResearchBatch(0)
assert(v.input.provenance[2].reference==now.input.provenance[2].reference)
assert(now.tokens[2]=='NEW2' and now.recipients[2][1])
assert(not chair.Summary(0,2).level)
assert(points(1)==0 and guide(cities[3])==0)
confirm();assert(points(1)==2)
""")
        self.assert_settled(lua, 'STORE_REPLACEMENT')

    def test_failure_in_one_reduction_does_not_ack_or_block_its_sibling(self):
        for effect in ('CHAIR', 'EXCHANGE'):
            with self.subTest(effect=effect):
                lua = session(MIXED)
                lua.execute(f"blocked='SPC_RESEARCH_{effect}_'")
                lua.execute("""
click(3,true)
local remove=P.RemoveBuilding
P.RemoveBuilding=function(b,id,...)
 if id:find(blocked,1,true)then return end
 return remove(b,id,...)
end
lose(11)
local x=shared.ResearchExchange
if blocked=='SPC_RESEARCH_CHAIR_'then
 assert(guide(cities[3])==7 and chair.Summary(0,3).total==7 and points(1)==2)
 assert(chair.errors[0][3]:find('CHAIR_REMOVE_FAILED'))
else
 assert(guide(cities[3])==0 and points(1)==4 and x.Summary(0,1).sum==8)
 assert(x.errors[0][1]:find('EXCHANGE_REMOVE_FAILED'))
end
assert(fc.retained==2 and fc.retryReady==0)
local n=created+removed
for i=1,100 do fixturePublication()end
assert(created+removed==n)
P.RemoveBuilding=remove
confirm();assert(guide(cities[3])==0 and points(1)==2)
""")
                self.assert_settled(lua, 'FAILED_WITHDRAWAL')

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
  ordered=true,coverOn={NETWORK_PROOF_PUBLISHED=true}})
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
