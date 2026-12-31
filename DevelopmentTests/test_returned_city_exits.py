"""5C.2. Real Claim/Store and network consumers under Lua 5.1.

The network fixture supplies the Store exit arguments and native city/route facts.
The Claim fixture exercises the Store's own dispatch on both sides of a return.
"""
from itertools import product
import unittest
from unittest.mock import patch

from lupa.lua51 import LuaRuntime

import test_store_write_boundaries as cities
from refactor_harness import legacy_source_observation
from test_city_peaceful_acquisition import SETUP as TRANSFERS
from test_investment_destruction import runtime as investment
from test_network_research_receipts import MIXED, session
from test_pu07a_completion_scope import SETUP as CLAIMS


LOOKUPS = """
function watchCity(id)
 local get=Players[0].GetCities;local hits=0
 Players[0].GetCities=function(player)
  local all=get(player);local find=all.FindID
  all.FindID=function(t,cid)
   if cid==id then hits=hits+1 end
   return find(t,cid)
  end
  return all
 end
 return function()return hits end
end
"""


class ClaimExit(unittest.TestCase):
    def test_returned_claim_drops_view_and_work_without_another_queue_notice(self):
        for changed, marker, active, queued in product((False, True), repeat=4):
            with self.subTest(changed=changed, marker=marker, active=active, queued=queued):
                with patch.object(cities, 'LuaRuntime', LuaRuntime), \
                        patch.object(cities, 'instrument_store', lambda source: source):
                    lua = cities.fixture()
                lua.execute(CLAIMS)
                lua.execute(TRANSFERS.replace("T.start()\n", ""))
                lua.execute(LOOKUPS + """
                local changed,marker,active,queued=...
                local c,peer=aCity,bCity
                local store,claims=shared.CityProgressionStore,shared.ClaimProjects
                local original=c:GetID()
                local id=changed and 902 or original
                local key=T.key(c)
                local function publish()Events.GameCoreEventPublishComplete.Fire()end
                local function handover(to,cid)
                 local owner=c:GetOwner()
                 mapTransfer(c,to,cid);final(c,CityTransferTypes.BY_GIFT,owner);publish()
                end
                local finishes=0
                local function start(city)
                 local q=city.q
                 q.size=1;q.target='PROJECT_SPC_CLAIM_RESEARCH'
                 q.GetCurrentProductionTypeHash=function()return 101 end
                 q.FinishProgress=function()finishes=finishes+1 end
                 claims.Request(0,{CityID=city:GetID(),Project=q.target,StartTurn=T.now()})
                 assert(store.ClaimState(0,city).timer.stage=='ACTIVE')
                end
                handover(6,448);T.turn(1)
                if not marker then c.s.values.TOKEN=nil end
                handover(0,id)
                assert(T.props()[key].current.cityID==id and c.q.buildings[201])
                if active then start(c)end
                start(peer);publish()
                local k,other='0:'..id,'0:'..peer:GetID()
                assert(claims.views[k].stage==(active and 'ACTIVE' or 'AVAILABLE'))
                local prior=claims.views[other]
                mapTransfer(c,9,907)
                if queued then Events.CityProductionUpdated.Fire(0,id)end
                final(c,CityTransferTypes.BY_GIFT,0)
                local r=T.props()[key]
                assert(store.Status(c).exitStatus=='WITHDRAWN' and r.loss.origin.cityID==original)
                assert(not r.claimTimer and not r.claim and not c.q.buildings[201])
                assert(not claims.views[k],'LOST_CLAIM_VIEW')
                -- Both the next publish and the turn boundary must ignore this city.
                local hits=watchCity(id)
                publish();Events.PlayerTurnDeactivated.Fire(0);publish()
                assert(hits()==0 and not claims.views[k] and finishes==0,'LOST_CLAIM_WORK')
                assert(claims.views[other]==prior and store.ClaimState(0,peer).timer.deactivated)
                """, changed, marker, active, queued)


# The six network owners receive distinct tickets and the Store's original,
# foreign and departing IDs. The native event order models a conquest.
DEPARTURE = """
function depart(id,original,trader)
 local c=cities[id];local x,y=c:GetX(),c:GetY()
 cities[id]=nil
 if id==capitalID then capitalID=2 end
 c.owner=9;c.id=901;c.GetX=function()return x end;c.GetY=function()return y end
 fixtureDrain=true
 GameEvents.CityBuilt.Fire(9,901,x,y);GameEvents.CityConquered.Fire(9,0,901,x,y)
 Events.CityRemovedFromMap.Fire(0,id);Events.CityAddedToMap.Fire(9,901,x,y);Events.CityInitialized.Fire(9,901,x,y)
 local loss={confirmed=true,origin={owner=0,cityID=original,x=x,y=y},target={owner=9,cityID=901,x=x,y=y}}
 for _,name in ipairs({'NetworkBridge','CultureNetwork','NetworkReception','ResearchChair','ResearchExchange','StandardizationEffects'})do
  exits[name](c,loss,{},id)
 end
 Events.CityTransfered.Fire(9,901,0,-1173539618)
 fixtureDrain=false;fixturePublication()
 local keep={}
 for row in routes:gmatch('[^;]+')do
  if tonumber(row:match('(%d+)$'))~=trader then keep[#keep+1]=row end
 end
 units[trader]=nil;routes=table.concat(keep,';');routeN=#keep;routeCount=routeN
 confirm();fire('PlayerTurnActivated',0);fixturePublication()
 assert(not view(id) and not net.players[0].input.cities[id] and fc.retained==0)
 return c
end
"""


class NetworkExit(unittest.TestCase):
    def test_guidance_and_exchange_forget_the_departing_holder(self):
        for cid, changed in product((1, 3), (False, True)):
            with self.subTest(city=cid, changed=changed):
                lua = session(MIXED)
                lua.execute(DEPARTURE)
                lua.execute(LOOKUPS + """
                local id,original=...
                click(3,true)
                assert(guide(cities[1])==7 and points(1)==4 and guide(cities[3])==7)
                local c=depart(id,original,id==1 and 10 or 11)
                assert(guide(c)==0)
                for bit=0,SPCResearchExchange.Bits-1 do
                 assert(not c.present['BUILDING_SPC_RESEARCH_EXCHANGE_'..bit])
                end
                local a,b=chair.Summary(0,id),shared.ResearchExchange.Summary(0,id)
                assert(a.total==nil and b.points==nil,'LOST_RESEARCH_SUMMARY')
                local hits=watchCity(id)
                if id==1 then
                 assert(guide(cities[3])==0);click(3,false);click(3,true)
                else
                 assert(points(1)==2)
                 for i=1,2 do
                  fc.Emit({owner=0,cityID=1,kinds={'D'},cause='DISTRICT_FACTS_DIRTY'})
                  fixturePublication()
                 end
                end
                assert(hits()==0 and fc.retained==0,'LOST_RESEARCH_DEPENDENCY')
                """, cid, 101 if changed else cid)

    def test_culture_forgets_only_the_departing_source_sample(self):
        for changed, pending in product((False, True), repeat=2):
            with self.subTest(changed=changed, pending=pending):
                lua = session(MIXED + """
                cities[5].kind='CULTURE';cities[5].active=4;cities[5].potential=4;complete(5,2)
                """)
                lua.execute(DEPARTURE)
                lua.execute("""
                local original,pending=...
                click(3,true);assert(amount(cities[3])==2)
                -- Test-only observation of the bounded source cache. No production API.
                local function up(fn,key)
                 for i=1,100 do
                  local name,value=debug.getupvalue(fn,i)
                  if name==key then return value end
                  if not name then break end
                 end
                 error(key)
                end
                local forget=up(exits.CultureNetwork,'forgetSource')
                local samples,counts=up(forget,'sourceSamples'),up(forget,'sourceCounts')
                assert(counts[0]==2 and samples['0:4'].eligible and samples['0:5'].eligible)
                if pending then dirty();assert(amount(cities[3])==2 and counts[0]==2)end
                depart(4,original,12)
                assert(amount(cities[3])==1 and not cn.records['0:4'])
                assert(not cn.records['0:3'].contributions[4] and cn.records['0:3'].contributions[5])
                assert(not samples['0:4'] and samples['0:5'].eligible and counts[0]==1,'LOST_CULTURE_SAMPLE')
                """, 101 if changed else 4)


# Isolate each Store callback before the native map or transfer listeners can
# clean its records. 1 as the original ID is a synthetic unrelated-key control.
DETACH = """
function detach(original)
 local c=cities[5];local x,y=c:GetX(),c:GetY()
 local loss={confirmed=true,origin={owner=0,cityID=original,x=x,y=y},target={owner=9,cityID=901,x=x,y=y}}
 fixtureDrain=true;cities[5]=nil;c.owner=9;c.id=901
 c.GetX=function()return x end;c.GetY=function()return y end
 return c,loss
end
"""


class DepartingEndpoint(unittest.TestCase):
    def test_bridge_prunes_the_departing_endpoint_inline_and_queued(self):
        for original, busy in product((5, 101, 1), (False, True)):
            with self.subTest(original=original, busy=busy):
                session(MIXED).execute(DETACH + """
                local original,busy=...
                local b=net.players[0]
                local peer=b.input.cities[1].reference
                assert(b.input.cities[5])
                local c,loss=detach(original)
                b.refreshing=busy
                local ok,why=pcall(exits.NetworkBridge,c,loss,{},5)
                b.refreshing=false
                if busy then
                 assert(not ok and why=='EXIT_NETWORK_QUEUED')
                 assert(b.input.cities[5]);net.FlushPending()
                else assert(ok,why)end
                assert(not b.input.cities[5],'DEPARTING_NETWORK_CITY_RETAINED')
                assert(b.input.cities[1].reference==peer and #b.routes==3)
                for _,r in ipairs(b.routes)do assert(r.oc~=5 and r.dc~=5)end
                local revision=b.inputRevision
                exits.NetworkBridge(c,loss,{},5)
                assert(b.inputRevision==revision and not b.refreshing)
                """, original, busy)

    def test_standardization_clears_the_last_local_key_before_transfer(self):
        for original in (5, 101, 1):
            with self.subTest(original=original):
                session(MIXED).execute(DETACH + """
                local peer=assert(std.records['0:1'])
                assert(std.records['0:5'] and stdValue(5)==14)
                std.errors['0:5']='OLD_ERROR'
                local c,loss=detach(...)
                exits.StandardizationEffects(c,loss,{},5)
                assert(not c.present.BUILDING_SPC_STD_14)
                assert(not std.records['0:5'] and not std.errors['0:5'],'DEPARTING_TEMPLATE_RECORD_RETAINED')
                assert(std.records['0:1']==peer)
                """, original)

    def test_industry_clears_armed_and_unarmed_work_after_exact_exit(self):
        for original, retry in product((5, 101, 1), (False, True)):
            with self.subTest(original=original, retry=retry), legacy_source_observation():
                lua = session(MIXED)
                lua.execute(LOOKUPS + DETACH + """
                local original,retry=...
                local info=P.Info
                P.Info=function(t,id)
                 if t=='Buildings' and tostring(id):find('BUILDING_SPC_DEV_INDUSTRY_LV1_',1,true)then return {Index=id}end
                 return info(t,id)
                end
                include('IndustrySupport');SPCIndustrySupport.Start(P,shared)
                local owner=shared.IndustrySupport;owner.ready=true
                owner.MarkCity(cities[1]);owner.MarkCity(cities[5])
                local c,loss=detach(original)
                Players[9]={GetCities=function()return {FindID=function(_,id)if id==901 then return c end end}end}
                local store,ticket=shared.CityProgressionStore,{}
                local attempts,acks=0,0
                store.RemoveOwned=function(target,record,names)
                 assert(target==c and record==loss and #names==9)
                 attempts=attempts+1
                 if retry and attempts==1 then error('INJECTED_REMOVAL_FAILURE',0)end
                end
                store.ExitCompleted=function(name,target,record,t,current)
                 assert(name=='IndustrySupport' and target==c and record==loss and t==ticket and current())
                 acks=acks+1;return true
                end
                local ok,why=pcall(exits.IndustrySupport,c,loss,ticket,5)
                if retry then
                 assert(not ok and why:find('INJECTED_REMOVAL_FAILURE') and acks==0)
                 owner.Audit({player=9,city=901})
                else assert(ok,why)end
                assert(acks==1 and attempts==(retry and 2 or 1))
                local departed,peer=watchCity(5),watchCity(1)
                owner.FlushPending(0);owner.FlushPending(0,true)
                assert(departed()==0 and peer()>0,'DEPARTING_INDUSTRY_WORK_RETAINED')
                """, original, retry)

    def test_development_startup_failure_is_forgotten_by_store_exit(self):
        for changed in (False, True):
            with self.subTest(changed=changed):
                investment().execute("""
                local c=other;local old=c:GetID();local id=(...) and 902 or old
                mapTransfer(c,3,451);final(c,CityTransferTypes.BY_GIFT,0);publish()
                assert(saved(peer).stage=='HELD_TRANSFER')
                mapTransfer(c,0,id);final(c,CityTransferTypes.BY_GIFT,3);publish()
                assert(saved(peer).stage=='ACTIVE')
                local raw=P.HasBuilding
                P.HasBuilding=function(bs,bid)
                 if bs==c.markers and tostring(bid):find('BUILDING_SPC_DEVELOPMENT',1,true)then
                  error('LOCAL_CARRIER_UNAVAILABLE',0)
                 end
                 return raw(bs,bid)
                end
                restart();P.HasBuilding=raw
                assert(dev.startupErrors['0:'..id])
                mapTransfer(c,9,907);final(c,CityTransferTypes.BY_GIFT,0)
                assert(shared.CityProgressionStore.Status(c).exitStatus=='WITHDRAWN')
                assert(saved(peer).loss.origin.cityID==old and moneyCalls==0)
                assert(not dev.startupErrors['0:'..id],'DEPARTING_DEVELOPMENT_ERROR_RETAINED')
                """, changed)


# Real Commerce, Store and both investment owners. Keep the three cities below
# Commerce III so the test needs no synthetic route or yield calculation.
COMMERCE = """
pool.Set(0,{[target.id]=2,[peer.id]=0,[origin.id]=0});publish()
local info=P.Info
P.Info=function(t,id)
 if t=='Buildings' and type(id)=='string' and
    (id:match('^BUILDING_SPC_COMMER') or id:match('^BUILDING_SPC_DEV_LV3_COM_') or id:match('^BUILDING_SPC_B061_'))then
  return {Index=id,BuildingType=id,InternalOnly=1}
 end
 return info(t,id)
end
P.Family=function(id)return P.Families[id]end
shared.NetworkBridge.DomesticProofRevision=function()return 0 end
include('Commerce')
SPCCommerce.Start(P,shared)
local com=shared.Commerce
com.Audit();publish()
local function handover(c,to,id)
 local from=c:GetOwner()
 mapTransfer(c,to,id);final(c,CityTransferTypes.BY_GIFT,from);publish()
end
"""


class CommerceExit(unittest.TestCase):
    def test_ineligible_departure_stops_investment_refresh_by_old_id(self):
        investment().execute(LOOKUPS + COMMERCE + """
        local k='0:'..target.id
        local sibling=assert(com.views['0:'..peer.id])
        assert(com.views[k].identity=='RESEARCH' and com.views[k].stage=='INELIGIBLE')
        assert(dev.views[k].reference.cityID==target.id)
        handover(research,6,451)
        assert(shared.CityProgressionStore.Status(research).exitStatus=='WITHDRAWN')
        assert(not com.views[k] and not dev.views[k],'DEPARTED_RESEARCH_VIEW')
        local departed,live=watchCity(target.id),watchCity(peer.id)
        dev.Audit({player=0});publish()
        assert(departed()==0 and live()>0,'DEPARTED_INVESTMENT_REFRESH')
        assert(com.views['0:'..peer.id]==sibling and moneyCalls==0)
        """)

    def test_return_survives_player_audit_and_next_exit_uses_current_id(self):
        for commercial, changed in product((True, False), repeat=2):
            with self.subTest(commercial=commercial, changed=changed):
                investment().execute(LOOKUPS + COMMERCE + """
                local commercial,changed=...
                local c=commercial and source or research
                local ref=commercial and origin or target
                local id=changed and 902 or ref.id
                local old,k='0:'..ref.id,'0:'..id
                local previous=assert(com.views[old])
                handover(c,6,451)
                local hits=watchCity(ref.id)
                handover(c,0,id)
                assert(saved(ref).stage=='ACTIVE' and saved(ref).current.cityID==id)
                local v=assert(com.views[k],'RETURNED_COMMERCE_VIEW_MISSING')
                assert(v~=previous and v.identity==previous.identity and v.token==ref.token)
                assert(dev.views[k].reference.cityID==id)
                dev.Audit({player=0});publish()
                if changed then assert(not com.views[old] and not dev.views[old] and hits()==0)end
                handover(c,9,907)
                assert(saved(ref).loss.origin.cityID==ref.id)
                assert(shared.CityProgressionStore.Status(c).exitStatus=='WITHDRAWN')
                assert(not com.views[k] and not dev.views[k],'SECOND_DEPARTURE_RETAINED')
                assert(com.views['0:'..peer.id] and moneyCalls==0)
                """, commercial, changed)

    def test_failed_withdrawal_keeps_view_until_store_retry(self):
        investment().execute(COMMERCE + """
        local c,k=research,'0:'..target.id
        local previous=assert(com.views[k])
        local access='BUILDING_SPC_COMMERCIALIZATION_ACCESS'
        c.markers[access]=true;c.markers.UNRELATED=true;removeFail=true
        handover(c,6,451)
        local store=shared.CityProgressionStore
        local pending=store.Status(c)
        assert(pending.exitStatus=='PARTIAL_HELD' and pending.exitErrors.Commerce:find('EXIT_REMOVE_UNCONFIRMED'))
        assert(c.markers[access] and com.views[k]==previous)
        removeFail=false;turn(1)
        assert(store.Status(c).exitStatus=='WITHDRAWN' and c.markers.UNRELATED and not c.markers[access])
        assert(not com.views[k] and not dev.views[k],'RETRIED_DEPARTURE_RETAINED')
        """)


if __name__ == '__main__':
    unittest.main()
