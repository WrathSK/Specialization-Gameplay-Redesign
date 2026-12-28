"""7A. Same-batch Exchange costs, pending reach and Manuscript commit boundaries."""
import unittest

from refactor_harness import legacy_source_observation
from test_network_research_receipts import session, RESEARCH, DEPTH
from test_research_manuscript import manuscript_runtime


METER = """
local exchange=shared.ResearchExchange
local take=exchange.AcceptFact
local count=P.Count
local read=shared.DistrictCompleteness.ReadFacts
local running=false
visits,depthReads,checks=0,0,0
P.Count=function(k,...)
 if running and k=='city_scan' then visits=visits+1 end
 return count(k,...)
end
shared.DistrictCompleteness.ReadFacts=function(pid,c,...)
 if running then depthReads=depthReads+1 end
 return read(pid,c,...)
end
exchange.AcceptFact=function(scope,...)
 checks=checks+1
 running=true
 local result=take(scope,...)
 running=false
 return result
end
function change(id)fc.Emit({owner=0,cityID=id,kinds={'D'},cause='DISTRICT_FACTS_DIRTY'})end
function batchD(n)
 local before=created+removed
 for i=1,n do change(i)end
 drain()
 return visits,depthReads,checks,created+removed-before,fc.pending,fc.retained
end
"""
FAULT = """
depths[2]=8
local base=shared.CityProgressionStore.Base
local facts=shared.EffectiveFacts.Read
local function fail(c)
 if c.id==unavailable then error('INJECTED_UNAVAILABLE')end
end
function interrupt(id)
 dirty();unavailable=id
 shared.CityProgressionStore.Base=function(pid,c)fail(c);return base(pid,c)end
 shared.EffectiveFacts.Read=function(pid,c)fail(c);return facts(pid,c)end
 publishRoutes()
end
function resume()
 shared.CityProgressionStore.Base=base;shared.EffectiveFacts.Read=facts
 confirm()
end
"""
SPLIT = """
cities[3].kind='COMMERCE'
routes='0,1,0,2,10;0,4,0,3,11';routeN=2
"""


class Delivery(unittest.TestCase):
    def test_one_owner_traversal_for_a_district_batch(self):
        for n in (1, 2, 3, 5):
            with self.subTest(cities=n):
                lua = session(RESEARCH+DEPTH)
                lua.execute(METER)
                self.assertEqual(lua.eval(f'batchD({n})'), (5, 4, 1, 0, 0, 0))
                lua.execute("""
                depths[2]=8;change(2);drain()
                assert(visits==10 and depthReads==8 and points(1)==4 and points(4)==4)
                for i=1,10 do fixturePublication()end
                assert(visits==10 and fc.retained==0)
                """)

    def test_failed_first_delivery_keeps_its_own_ticket(self):
        session(RESEARCH+DEPTH).execute(METER+"""
        local take=exchange.AcceptFact
        local refused
        exchange.AcceptFact=function(scope)
         if not refused then refused=scope.city;error('INITIAL_DELIVERY_FAILED',0)end
         return take(scope)
        end
        depths[2]=8;batchD(5)
        assert(points(1)==4 and points(4)==4 and visits==5)
        assert(fc.retained==1 and fc.retainedScopes==1)
        assert(bindings.errors.ResearchExchange:find('INITIAL_DELIVERY_FAILED'))
        -- An unchanged route report does not supply the missing city receipt.
        confirm();assert(fc.retained==1)
        change(refused);drain();assert(fc.retained==0)
        """)

    def test_change_during_audit_belongs_to_the_next_drain(self):
        session(RESEARCH+DEPTH).execute(METER+"""
        local take=exchange.AcceptFact
        exchange.AcceptFact=function(scope)
         exchange.AcceptFact=take
         local ok=take(scope)
         depths[2]=8;change(2)
         return ok
        end
        batchD(5)
        assert(fc.pending==1 and visits==5 and points(1)==2)
        drain()
        assert(fc.retained==0 and fc.pending==0 and visits==10 and points(1)==4)
        """)


class PendingExchange(unittest.TestCase):
    def test_disconnected_city_cannot_block_another_source(self):
        session(RESEARCH+DEPTH).execute(FAULT+"""
        interrupt(3)
        local view=net.CurrentResearchBatch(0)
        assert(view.rolesPending[3] and not net.TransactionCurrent(0))
        assert(points(1)==4 and points(4)==4 and fc.retained>0)
        assert(not shared.ResearchExchange.errors[0][1])
        resume();assert(fc.retained==0)
        """)

    def test_only_the_source_sending_to_an_uncertain_hub_waits(self):
        session(RESEARCH+SPLIT+DEPTH).execute(FAULT+"""
        depths[3]=6
        interrupt(3)
        assert(not net.TransactionCurrent(0))
        assert(points(1)==4 and points(4)==2)
        assert(shared.ResearchExchange.errors[0][4]:find('EXCHANGE_NETWORK_ROLE_PENDING'))
        resume();assert(points(4)==3 and fc.retained==0)
        """)

    def test_paid_receiver_links_the_two_hubs_even_before_a_decision(self):
        session(RESEARCH+SPLIT+DEPTH+"""
        routes=routes..';0,5,0,2,12;0,5,0,3,13';routeN=4
        """).execute(FAULT+"""
        click(5,true)
        local old=points(1)
        interrupt(3)
        assert(net.CurrentResearchBatch(0).rolesPending[5])
        assert(points(1)==old and shared.ResearchExchange.errors[0][1]:find('EXCHANGE_NETWORK_ROLE_PENDING'))
        resume();assert(points(1)==6 and fc.retained==0)
        """)


    def test_unblocked_membership_survives_each_possible_resolution(self):
        # 60 small domestic graphs / fault sites. Compare actual relations
        # for every unblocked source at every relevant role and level.
        checks = 0
        for extra in ('', '0,4,0,3,11', '0,4,0,2,11', '0,3,0,1,11', '0,3,0,2,11'):
            for fifth in ('', '0,5,0,2,12', '0,5,0,3,13', '0,5,0,2,12;0,5,0,3,13'):
                routes = ';'.join(t for t in ('0,1,0,2,10', extra, fifth) if t)
                for who in (2, 3, 5):
                    with self.subTest(routes=routes, unavailable=who):
                        lua = session(RESEARCH + DEPTH + "cities[3].kind='COMMERCE';" +
                                      f"routes='{routes}';routeN={len(routes.split(';'))}")
                        if fifth:
                            lua.execute("click(5,true)")
                        lua.execute(FAULT + f"interrupt({who})")
                        checks += lua.execute(COMPARE)
        self.assertEqual(checks, 2992)


COMPARE = """
local b=net.players[0]
local v=net.CurrentResearchBatch(0)
assert(v.rolesPending[unavailable])
local input={capital=b.input.capital,cities={}}
for id,f in pairs(b.input.cities)do
 local row={}
 for k,x in pairs(f)do row[k]=x end
 input.cities[id]=row
end
local unknown=input.cities[unavailable]
local checks=0
for _,kind in ipairs({'RESEARCH','COMMERCE','NONE'})do
 unknown.specialization=kind
 for level=0,kind=='NONE' and 0 or 4 do
  unknown.active=level;unknown.potential=kind=='NONE' and 0 or 4
  local _,_,recipients=SPCNetworkInput.Relations(0,b.routes,input,function()return {}end)
  local actual=recipients.RESEARCH or {}
  for _,source in ipairs({1,4})do
   if source~=unavailable and not v.exchangePending[source]then
    for cid in pairs(input.cities)do if cid~=source then
     checks=checks+1
     assert((actual[cid] and actual[cid][source] or false)==(v.recipients[cid] and v.recipients[cid][source] or false),source..':'..cid..' '..kind)
    end end
   end
  end
 end
end
return checks
"""


LEDGER = """
local key=SPCResearchManuscriptProjects.LEDGER..'0'
local get,set=Game.GetProperty,Game.SetProperty
local reads,writes=0,0
local mode=...
Game.GetProperty=function(o,k)
 if k==key and writes==0 then
  reads=reads+1
  if mode=='stale' and reads==2 then return nil end
  if mode=='throw' and reads==1 then error('MANUSCRIPT_INPUT_FAILED',0)end
 end
 return get(o,k)
end
Game.SetProperty=function(o,k,v)
 if k==key then
  writes=writes+1
 end
 return set(o,k,v)
end
"""


class ManuscriptLedger(unittest.TestCase):
    @staticmethod
    def setup(spend):
        with legacy_source_observation():
            lua = manuscript_runtime()
            lua.execute("c=S.city(1);S.setup();S.gp(3);S.begin(c)")
            if not spend:
                lua.execute("S.endturn()")
            return lua

    def test_earn_and_spend_each_use_one_basis_and_one_comparison(self):
        for spend in (False, True):
            with self.subTest(spend=spend):
                action = 'S.endturn()' if spend else 'S.gp(1)'
                self.setup(spend).execute(LEDGER+action+"""
                assert(writes==1 and reads==2)
                local l=get(Game,key)
                assert(l.earned==... and l.spent==1 and S.prepared(c).seq==1)
                """, 3 if spend else 4)

    def test_missing_comparison_or_thrown_input_never_overwrites_history(self):
        for mode in ('stale', 'throw'):
            for spend in (False, True):
                with self.subTest(mode=mode, spend=spend):
                    action = 'S.endturn()' if spend else 'S.gp(1)'
                    self.setup(spend).execute(LEDGER+action+"""
                    assert(writes==0)
                    local l=get(Game,key)
                    assert(l.earned==3 and l.spent==select(2,...))
                    assert((S.prepared(c)~=nil)==(l.spent==1))
                    """, mode, 0 if spend else 1)
