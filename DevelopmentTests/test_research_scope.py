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
local compute=SPCResearchExchange.Points
calculations=0
SPCResearchExchange.Points=function(ds)
 if running then calculations=calculations+1 end
 return compute(ds)
end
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


CAMPUS = """
-- Real depth invalidation and calculation with simulated catalog and native rows.
include('DistrictCompleteness')
local campus='DISTRICT_CAMPUS'
local catalog={revision=1,buildings={},Domain=function(t)return t end}
-- Use names supported by the Guidance writer. Synthetic tiers expose sums 4, 6 and 8.
local names={'BUILDING_RESEARCH_LAB','BUILDING_UNIVERSITY','BUILDING_LIBRARY'}
for offset,tier in ipairs({4,2,2})do
 local index=800+offset
 local name=names[offset]
 catalog.buildings[index]={type=name,index=index,tier=tier,ordinary=true,domain=campus}
 info[index]={Index=index,BuildingType=name,PrereqDistrict=campus}
end
SPCOrdinaryBuildingCatalog.Read=function()return catalog end
for id,c in pairs(cities)do
 local districts,queue=c.GetDistricts,c.GetBuildQueue
 function c:GetDistricts()
  local list=districts(self)
  list:GetDistrictByIndex(0).GetType=function()return campus end
  return list
 end
 function c:GetBuildQueue()
  local q=queue(self);q.CurrentlyBuilding=function()end;return q
 end
 for index=801,803 do
  c.present[index]=index==801;c.locations[index]=id*100;c.damage[index]=false
 end
end
SPCDistrictCompleteness.Start(P,shared)
for id,c in pairs(cities)do
 local facts=shared.DistrictCompleteness.ReadFacts(0,c,c.token)
 assert(facts.validity=='VERIFIED' and facts.value.domains.DISTRICT_CAMPUS.value==4)
end
function build(id,index)
 cities[id].present[index]=true
 GameEvents.BuildingConstructed.Fire(0,id,index)
end
"""


class Delivery(unittest.TestCase):
    def test_each_district_city_recomputes_without_duplicate_writes(self):
        for n in (1, 2, 3, 5):
            with self.subTest(cities=n):
                lua = session(RESEARCH+DEPTH)
                lua.execute(METER)
                self.assertEqual(lua.eval(f'batchD({n})'), (5*n, 4*n, n, 0, 0, 0))
                lua.execute("""
                local n=...
                assert(calculations==2*n)
                local before=created+removed
                depths[2]=8;change(2);drain()
                assert(points(1)==4 and points(4)==4 and created+removed-before==4)
                for i=1,10 do fixturePublication()end
                assert(visits==5*(n+1) and depthReads==4*(n+1) and calculations==2*(n+1))
                assert(checks==n+1 and fc.retained==0 and fc.pending==0)
                """, n)

    def test_failed_delivery_keeps_only_its_own_ticket(self):
        for failed in (1, 3, 5):
            with self.subTest(failed=failed):
                session(RESEARCH+DEPTH).execute(METER+"""
                local failed=...
                local accept=exchange.AcceptFact
                local attempts,refused=0,nil
                exchange.AcceptFact=function(scope)
                 attempts=attempts+1
                 if attempts==failed then refused=scope.city;error('DELIVERY_FAILED',0)end
                 return accept(scope)
                end
                depths[2]=8
                local before=created+removed
                batchD(5)
                assert(attempts==5 and visits==20 and calculations==8)
                assert(points(1)==4 and points(4)==4 and created+removed-before==4)
                assert(fc.retained==1 and fc.retainedScopes==1)
                assert(bindings.errors.ResearchExchange:find('DELIVERY_FAILED'))
                -- An unchanged route report does not supply the missing city receipt.
                confirm();assert(fc.retained==1)
                change(refused);drain();assert(fc.retained==0)
                """, failed)

    def test_depth_exception_survives_a_later_successful_visit(self):
        for position in (1, 3, 5):
            for read_city in (1, 2):
                with self.subTest(position=position, read_city=read_city):
                    session(RESEARCH).execute(CAMPUS+METER+"""
                    local position,readCity=...
                    local accept,reader=exchange.AcceptFact,shared.DistrictCompleteness.ReadFacts
                    local source,refused
                    exchange.AcceptFact=function(scope)
                     if checks+1==position then refused=scope.city end
                     return accept(scope)
                    end
                    shared.DistrictCompleteness.ReadFacts=function(pid,c,...)
                     if running then
                      if c.id==1 or c.id==4 then source=c.id end
                      if checks==position and source==1 and c.id==readCity then error('INJECTED_DEPTH_READ',0)end
                     end
                     return reader(pid,c,...)
                    end
                    -- The triggering city, credited source and failing read can all differ.
                    local before=exchange.changes
                    build(2,802);build(2,803)
                    batchD(5)
                    assert(checks==5 and visits==25 and calculations==9 and not exchange.busy)
                    assert(points(1)==4 and points(4)==4 and exchange.changes-before==4)
                    assert(fc.retained==1 and fc.retainedScopes==1 and fc.retryReady==0)
                    local err=exchange.Summary(0,1).error
                    if position==5 then assert(err=='INJECTED_DEPTH_READ')else assert(not err)end
                    for i=1,3 do fixturePublication()end
                    assert(checks==5 and fc.retained==1)
                    change(refused);drain()
                    assert(not exchange.Summary(0,1).error and fc.retained==0 and checks==6)
                    assert(exchange.changes-before==4)
                    local found=0
                    for _,e in ipairs(shared.ErrorLog.entries)do
                     if e.text=='INJECTED_DEPTH_READ' then
                      assert(e.label=='ResearchExchange:Depth:0:1:'..readCity)
                      found=found+e.count
                     end
                    end
                    assert(found==1,'EXCHANGE_FIRST_CAUSE_LOST')
                    """, position, read_city)

    def test_depth_wait_and_report_do_not_log_production_exceptions(self):
        session(RESEARCH).execute(CAMPUS+METER+"""
        local dc=shared.DistrictCompleteness
        local read=dc.ReadFacts
        dc.ReadFacts=function(pid,c,...)
         if running and c.id==2 then
          return {validity='UNKNOWN',availability='TEMPORARILY_UNAVAILABLE',error='DC_CAPTURE_IN_PROGRESS'}
         end
         return read(pid,c,...)
        end
        build(2,802);drain()
        assert(exchange.Summary(0,1).error:find('EXCHANGE_DEPTH_UNAVAILABLE') and fc.retained==1)
        assert(points(1)==2 and points(4)==2)
        dc.ReadFacts=read
        change(2);drain()
        assert(points(1)==3 and points(4)==3 and fc.retained==0)
        dc.ReadSummary=function()error('REPORT_ONLY',0)end
        assert(exchange.Describe(0,cities[1]):find('REPORT_ONLY'))
        dirty();batchD(2)
        assert(exchange.Summary(0,1).error:find('EXCHANGE_NETWORK_PENDING'))
        for _,e in ipairs(shared.ErrorLog.entries)do
         assert(not e.label:find('ResearchExchange:Depth:',1,true) and e.text~='REPORT_ONLY')
        end
        """)

    def test_change_between_deliveries_still_owns_the_next_drain(self):
        session(RESEARCH+DEPTH).execute(METER+"""
        local accept=exchange.AcceptFact
        exchange.AcceptFact=function(scope)
         exchange.AcceptFact=accept
         local ok=accept(scope)
         depths[2]=8;change(2)
         return ok
        end
        batchD(5)
        assert(fc.pending==1 and visits==25 and points(1)==4 and points(4)==4)
        local before=created+removed
        drain()
        assert(fc.retained==0 and fc.pending==0 and visits==30 and calculations==12)
        assert(created+removed==before and points(1)==4 and points(4)==4)
        """)

    def test_same_city_before_delivery_reads_latest_depth_once(self):
        session(RESEARCH).execute(CAMPUS+METER+"""
        build(2,802);build(2,803)
        assert(fc.pending==1)
        drain()
        assert(checks==1 and calculations==2 and points(1)==4 and points(4)==4)
        assert(fc.retained==0 and fc.pending==0 and not next(bindings.errors))
        """)

    def test_change_inside_traversal_is_visible_to_next_city_and_next_drain(self):
        for another in (False, True):
            with self.subTest(another_city=another):
                session(RESEARCH).execute(CAMPUS+"""
                local another=...
                if another then build(3,802)end
                build(2,802)
                assert(fc.pending==(another and 2 or 1))
                -- Both sources use city 2. Change its actual fact after the first calculation.
                local compute=SPCResearchExchange.Points
                local sums={}
                SPCResearchExchange.Points=function(ds)
                 local points,sum=compute(ds)
                 sums[#sums+1]=sum
                 if #sums==1 then build(2,803)end
                 return points,sum
                end
                drain()
                assert(table.concat(sums,',')==(another and '6,8,8,8' or '6,8'))
                assert(math.min(points(1),points(4))==(another and 4 or 3))
                assert(math.max(points(1),points(4))==4 and fc.pending==1 and fc.retainedScopes==1)
                drain()
                assert(table.concat(sums,',')==(another and '6,8,8,8,8,8' or '6,8,8,8'))
                assert(points(1)==4 and points(4)==4)
                assert(fc.retained==0 and fc.pending==0 and not next(bindings.errors))
                """, another)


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
