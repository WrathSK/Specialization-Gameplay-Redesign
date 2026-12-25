"""4A / 4B. Actual network notification and research writers in Lua 5.1.

Native routes, city facts, Campus depth, buildings, transport and other unrelated
owners are doubles. No settlement, native player timing or UI freshness claim.
"""
import unittest

from refactor_harness import legacy_source_observation, measure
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
function confirm()
 -- The inherited fixture flushes inside Refresh and again after Receive.
 -- Model the one publication after the route operation returns.
 fixtureDrain=true
 send(routes,routeN)
 fixtureDrain=false
 fixturePublication()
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
dirty();click(5,false)
assert(not view(5).enabled and not net.TransactionCurrent(0))
assert(fc.retained>=2)
""")
        # Interim price and passive withdrawals are a separate 4C decision.
        measure('4A_warm_during_wait', lua.eval('cost(5),guide(cities[5]),points(1),points(4)'))
        lua.execute("""
tracking();confirm();ownerCalls();expect5(false)
assert(propertyWrites==2)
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
click(5,true);dirty();click(5,false);click(5,true);click(1,true);click(4,true)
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
        # Measure the interim state for 4C without approving a withdrawal policy here.
        for label, setup, final in [('industry', INDUSTRY, (0, 0, 12, 0)),
                                    ('culture', CULTURE, (0, 0, 0, 1))]:
            with self.subTest(domain=label):
                src = session(setup)
                src.execute('click(3,true)')
                lua = reload_city_state(src, setup)
                lua.execute("click(3,false);assert(not net.TransactionCurrent(0) and propertyWrites==1)")
                values = 'cost(3),guide(cities[3]),stdValue(3),amount(cities[3])'
                measure('4A_cold_during_wait_' + label, lua.eval(values))
                lua.execute('confirm();assert(not view(3).enabled)')
                self.assertEqual(lua.eval(values), final)
                self.assert_settled(lua, 'COLD_OFF')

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
