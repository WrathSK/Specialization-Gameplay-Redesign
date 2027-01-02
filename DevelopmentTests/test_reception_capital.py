"""C2. Real switch, fact publication, commerce proof, investment panel and requests.

The engine, transport timing, control widgets, city facts, treasury and capital
storage are doubles. Gameplay request handling and publication are exact source
fragments. This simulation makes no claim about native event ordering.
"""
import unittest
from unittest.mock import patch

from refactor_harness import Context, ROOT, TrackedLua51, legacy_source_observation, measure
import test_b239_commerce as commerce
from test_b397_network_transport import attach_background
import test_culture_network as network


OWNERS = r"""
shared.Events={};era=1
Game.GetLocalPlayer=function()return 0 end
function pushRoutes(pid,p)
 assert(p.OnStart=='SPC_P0_Request' and p.Action=='NETWORK_PUSH')
 GameEvents[p.OnStart].Fire(pid,p)
 assert(shared.RequestDepth==0 and shared.RequestIngress.action==p.Action)
end
P.Observe=function()end
local supported=P.IsTestPlayer
P.IsTestPlayer=function(pid)
 local ok=supported(pid)
 return ok,nil,ok and 'ELIGIBLE' or 'INELIGIBLE'
end
local store=shared.CityProgressionStore
-- This network fixture has one investment owner and no city lifecycle events.
store.RegisterDestruction=function(name,fn)
 assert(name=='CapitalInvestment' and not store.capitalDestruction)
 store.capitalDestruction=fn
end
store.CapitalReference=function(token)
 for _,c in pairs(cities)do
  if c.token==token then
   local ref=store.HistoricalReference(c);ref.changes=0;ref.stage='ACTIVE'
   return ref
  end
 end
end
store.InstitutionHistory=function()return {1,2,3,4}end
store.VisitCapital=function(pid)assert(pid==0 and not signed)end
store.CapitalState=function(pid,c)
 assert(pid==0)
 if c:GetID()==2 then return {value=SPCCapitalInvestmentModel.Copy(signed),token=c.token}end
 return {token=c.token}
end
capitalWrites=0
store.WriteCapital=function(pid,c,old,value)
 local model=SPCCapitalInvestmentModel
 assert(pid==0 and c:GetID()==2 and model.Same(old,signed))
 model.Validate(value);signed=model.Copy(value);capitalWrites=capitalWrites+1
end
balance=1000;payments={}
Players[0].GetTreasury=function()
 return {GetGoldBalance=function()return balance end,
         ChangeGoldBalance=function(_,delta)
          payments[#payments+1]=delta;balance=balance+delta
         end}
end
properties={SPC_NETWORK_RECEPTION_0_CITY1=1,SPC_NETWORK_RECEPTION_0_CITY5=5}
function Game:GetProperty(key)return properties[key]end
function P.SetProperty(o,key,value)assert(o==Game);properties[key]=value end
for _,kind in ipairs({'RESEARCH','CULTURE','INDUSTRY'})do
 local id='BUILDING_SPC_NETWORK_COST_'..kind
 info[id]={Index=id,BuildingType=id,InternalOnly=1,PrereqDistrict='DISTRICT_CITY_CENTER'}
end
include('NativeFacts');SPCNativeFacts.New(P,shared)
include('CityProgressionStore');SPCCityProgressionStore.BindReception(P,store)
include('NetworkReception');SPCNetworkReception.Start(P,shared);reception=shared.NetworkReception
include('CapitalInvestment');SPCCapitalInvestment.Start(P,shared);capital=shared.CapitalInvestment
-- These other subscribers own no effects or investments in this fixture.
shared.DevelopmentInvestment={SourceChanged=function()end,AcceptFact=function(e)
 return shared.FactChanges.Receipt(e,'IRRELEVANT','FIXTURE_OUTSIDE_SCOPE')
end}
for _,name in ipairs({'ResearchChair','ResearchExchange','StandardizationEffects'})do
 shared[name]={AcceptFact=function()return true end}
end
include('FactConsumerBindings');SPCFactConsumerBindings.New(shared)
"""

# Production registers the fact drain before the other gameplay listeners.
# Those listeners already exist in the shared city fixture. Deliver the two
# ordered groups in one engine publication, with no direct consumer calls.
PUBLICATION = r"""
local changes=shared.FactChanges
local composition={sealed=true}
local Events=events()
function publish()
 Events.GameCoreEventPublishComplete.Fire()
 assert(not shared.FactPropagationError,shared.FactPropagationError)
 GP.GameCoreEventPublishComplete.Fire()
 UP.GameCoreEventPublishComplete.Fire()
end
"""

CONTROLS = r"""
local function control()
 local c={SetDisabled=function(self,disabled)self.disabled=disabled end,
          RegisterCallback=function(self,key,fn)self.click=fn end}
 return setmetatable(c,{__index=function()return function()return 25 end end})
end
local function controls()
 return setmetatable({},{__index=function(t,key)local v=control();t[key]=v;return v end})
end
rows={}
InstanceManager={new=function(_,name)
 local m={items={},ResetInstances=function(self)self.items={}end,
          GetInstance=function(self)local c=controls();self.items[#self.items+1]=c;return c end}
 rows[name]=m;return m
end}
UIManager={GetScreenSizeVal=function()return 1920,1080 end}
ContextPtr=control()
ContextPtr.SetInitHandler=function(_,fn)initPanel=fn end
Controls=controls();Mouse={eLClick=1};SystemUpdateUI={ScreenResize=1}
LuaEvents=events()
for _,event in ipairs({LuaEvents.SPC_CapitalOpen,LuaEvents.SPC_B205TrainingTrace})do
 setmetatable(event,{__call=function(e,...)e.Fire(...)end})
end
local backgroundRequest=UI.RequestPlayerOperation
local pending
function UI.RequestPlayerOperation(pid,op,p)
 if p.OnStart=='SPC_P0_Request' and p.Action:match('^CAPITAL_')then
  assert(pid==0 and op==1 and not pending);pending=p;return true
 end
 return backgroundRequest(pid,op,p)
end
function receive(action)
 local p=assert(pending,'missing panel request');pending=nil
 assert(p.Action==action and p.CityID==2)
 GameEvents[p.OnStart].Fire(0,p)
 assert(shared.RequestDepth==0 and shared.RequestIngress.action==action and shared.LastToken==p.Token)
 local ack=assert(capital.lastRequest);assert(ack.token==p.Token)
 UP.GameCoreEventPublishComplete.Fire()
 return ack
end
"""

ACTIONS = r"""
initPanel()
local observer={Observe=function()end}
local investment=SPCCapitalInvestmentUI.New(P,nil,observer)
function sendReception(id)
 local action=SPCNetworkReceptionUI.New(P,function(pid,op,p)
  assert(pid==0 and op==1 and p.OnStart=='SPC_SetNetworkReception' and p.CityID==id)
  GameEvents[p.OnStart].Fire(pid,p)
 end,nil,observer)
 local q={City=cities[id],ProjectItems={}}
 action.Items(q)
 assert(#q.ProjectItems==1 and not q.ProjectItems[1].Disabled)
 assert(action.Before(q.City,q.ProjectItems[1],false)==false)
 assert(not reception.requestError,reception.requestError)
end
function switchCity(enabled)
 sendReception(3)
 publish()
 local v=reception.views['0:3']
 assert(v.enabled==enabled and not v.pending and #v.charged==0 and #v.preview==0)
 assert(properties.SPC_NETWORK_RECEPTION_0_CITY3==(enabled and 3 or nil))
end
function openPanel()
 local q={City=cities[2],ProjectItems={{Type=SPCCapitalInvestmentUI.PROJECT}}}
 investment.Items(q)
 assert(#q.ProjectItems==1 and q.ProjectItems[1].SPC_CapitalAction)
 assert(investment.Before(q.City,q.ProjectItems[1],false)==false)
 assert(receive('CAPITAL_OPEN').accepted)
 rows.CapitalDomain.items[2].Root.click()
 assert(receive('CAPITAL_REFRESH').accepted)
 if #rows.CapitalMode.items==0 then
  assert(Controls.Confirm.disabled)
  return false
 end
 rows.CapitalMode.items[1].Root.click()
 return not Controls.Confirm.disabled
end
function confirm()
 assert(not Controls.Confirm.disabled)
 Controls.Confirm.click()
end
function finishSigning()
 local ack=receive('CAPITAL_CONFIRM')
 assert(ack.accepted,ack.reason)
 assert(#payments==1 and payments[1]==-250 and balance==750)
 local c=assert(signed.contracts.DISTRICT_THEATER)
 assert(c.stage=='ACTIVE' and c.principal==250 and c.mode=='STABLE')
 return c
end
function sign()
 confirm()
 return finishSigning()
end
function checkDelivery()
 local errors=shared.ErrorLog and shared.ErrorLog.entries
 assert(not errors or #errors==0,errors and errors[1] and errors[1].text)
 assert(not com.error and not capital.error and not shared.FactPropagationError)
 assert(not next(shared.FactBindings.errors) and not next(shared.FactChanges.errors))
 assert(shared.FactChanges.pending==0 and shared.FactChanges.retained==0)
 assert(not next(reception.errors[0]))
end
function setUpCommerce()
 local v=com.views['0:2']
 GameEvents.SPC_P0_Request.Fire(0,{Action='COMMERCE_SELECT',CityID=2,Domain='DISTRICT_THEATER',
  Enabled=1,Reference=v.reference,CityToken=v.token,Revision=v.revision,Token='SETUP'})
 assert(shared.LastToken=='SETUP' and com.lastRequest.accepted)
 publish();publish()
 assert(ownedGold(cities[2])==18 and com.TransactionCurrent(0,2))
 checkDelivery()
end
function offers()
 local v=capital.views['0:2']
 assert(v.stage=='READY' and v.canSign and #v.domains==3)
 local result={}
 for i,id in ipairs({'DISTRICT_CAMPUS','DISTRICT_THEATER','DISTRICT_INDUSTRIAL_ZONE'})do
  local row=v.domains[i]
  assert(row.id==id and row.canSign and row.quote and row.quote.principal==250)
  result[i]=row.quote
 end
 assert(result[2].C==1.25)
 return result
end
function routeSignal()
 GP.TradeRouteActivityChanged.Fire(0,10)
 UP.TradeRouteActivityChanged.Fire(0,10)
 publish();idle(2);publish()
end
"""


def scenario(initial_cities=''):
    def network_fixture():
        vm = network.fixture(ready=False)
        if initial_cities:
            vm.execute(initial_cities)
        return vm

    with (legacy_source_observation(), patch.object(network, 'LuaRuntime', TrackedLua51),
          patch.object(commerce, 'network_fixture', network_fixture)):
        vm = commerce.fixture(attach=False)
        vm.execute(OWNERS)
        vm.execute(Context.fragment('Mod/Gameplay.lua', 'local function stage(value)',
                                    '-- Completion status is reported'))
        vm.execute(PUBLICATION + Context.fragment(
            'Mod/Gameplay.lua', ' local draining=false',
            "\nend,nil,{deferNativeSubscriptions=true})\n\ncomposition.Run('CityProgressionStore'"))
        attach_background(vm)
        vm.execute(CONTROLS)
        include = vm.globals().include

        def panel_include(name):
            if name != 'InstanceManager':
                include('UI/' + name if name in ('CapitalInvestmentUI', 'CommercePresentation') else name)

        vm.globals().include = panel_include
        vm.execute((ROOT / 'Mod/UI/NetworkReceptionUI.lua').read_text())
        vm.execute((ROOT / 'Mod/UI/CapitalInvestmentPanel.lua').read_text())
        vm.execute(ACTIONS)
        vm.execute('Events=GP;GP.LoadScreenClose.Fire();UP.LoadScreenClose.Fire();publish();publish()')
        vm.execute('checkDelivery();setUpCommerce()')
        return vm


def insight_scenario(initial_cities):
    vm = scenario(initial_cities + """
      cities[3].kind='CULTURE';cities[3].potential=4;cities[3].active=4
      complete(3,1);complete(4,1)
    """)
    vm.execute(Context.fragment('Mod/CityProgressionStore.lua', 'local function publishFact(',
                                '-- Fixed pre-commit return duties') + """
      shared.CultureInsightsTourism={AcceptFact=function()return true end}
      function addInsight(category,revision)
       local c=cities[4]
       complete(4,2,category)
       publishFact(shared,c,'INSIGHTS_COMMITTED',{current={owner=0,cityID=4,x=c:GetX(),y=c:GetY()},
        base={token=c.token},revision=revision},nil,'INSIGHTS')
       publish();publish();checkDelivery()
      end
    """)
    return vm


class ReceptionCapital(unittest.TestCase):
    def test_two_commercial_cities_only_the_connected_one_needs_yield_reads(self):
        vm = scenario("cities[3].kind='COMMERCE';cities[3].potential=3;cities[3].active=3")
        vm.execute("""
          local before=capital.Refresh(0,3,true)
          assert(before.canSign and #before.domains==3 and com.TransactionCurrent(0,3))
          assert(openPanel());local initial=offers();Controls.Close.click()
          local rev=com.views['0:3'].revision
          nativeReads={};depthReads={}
          sendReception(4);publish();checkDelivery()
          -- The fixture fires BuildingAddedToMap for both real cost writes.
          assert(#reception.views['0:4'].charged==2)
          assert(nativeReads['4:CULTURE']==1 and depthReads[2]==1 and not depthReads[3])
          assert(com.TransactionCurrent(0,2) and openPanel() and eq(initial,offers()))
          local after=capital.Refresh(0,3,true)
          assert(com.views['0:3'].revision==rev and com.TransactionCurrent(0,3),'UNRELATED_CENTER_STALE')
          assert(after.canSign and eq(before.domains,after.domains))
          checkDelivery()
        """)

    def test_insight_changes_only_the_disabled_preview_and_relevant_effects(self):
        vm = insight_scenario("cities[5].kind='COMMERCE';cities[5].potential=3;cities[5].active=3")
        vm.execute("""
          -- Two Culture sources send the same completed civilization to hub 2.
          routeRows[2].OriginCityID=3;routeRows[3]=nil;routeCount=2
          routeSignal();publish();checkDelivery()
          local before=capital.Refresh(0,5,true)
          assert(before.canSign and #before.domains==3 and com.TransactionCurrent(0,5))
          local proof=net.ProofRevision(0);local sent=requests;local domestic=net.DomesticProofRevision(0)
          local routes=net.players[0].fingerprint
          for i,category in ipairs({'PEOPLE','WORKS','PLACES'})do
           addInsight(category,i+1)
           local v=reception.views['0:3']
           assert(not v.enabled and #v.charged==0 and #v.preview==(i==3 and 1 or 0))
           if i==3 then assert(v.preview[1]=='CULTURE')end
           assert(net.ProofRevision(0)==proof+(i==3 and 1 or 0))
           assert(net.DomesticProofRevision(0)==domestic)
           assert(net.TransactionCurrent(0) and requests==sent and net.players[0].fingerprint==routes)
           local after=capital.Refresh(0,5,true)
           assert(com.TransactionCurrent(0,5) and after.canSign,'PREVIEW_BLOCKED_CAPITAL')
           assert(eq(before.domains,after.domains))
          end
        """)

    def test_content_for_two_receivers_keeps_player_wide_delivery(self):
        vm = insight_scenario("cities[1].kind='CULTURE';cities[1].potential=4;cities[1].active=4;complete(1,1)")
        vm.execute("""
          routeRows[3].OriginCityID=3;routeSignal();publish();checkDelivery()
          local domestic=net.DomesticProofRevision(0);local take=com.AcceptFact;local notices=0
          com.AcceptFact=function(e,...)
           assert(e.causes.NETWORK_CONTENT and e.city==nil)
           notices=notices+1;return take(e,...)
          end
          for i,category in ipairs({'PEOPLE','WORKS','PLACES'})do addInsight(category,i+1)end
          local enabled,disabled=reception.views['0:1'],reception.views['0:3']
          assert(enabled.charged[1]=='CULTURE' and disabled.preview[1]=='CULTURE' and #disabled.charged==0)
          assert(notices==1 and net.DomesticProofRevision(0)==domestic+1)
          assert(com.TransactionCurrent(0,2) and openPanel())
        """)

    def test_changed_capital_source_rejects_old_terms_then_signs_once(self):
        scenario().execute("""
          -- Culture contributes to the capital. Hub 2 can receive it only by opting in.
          routeRows[1].DestinationCityID=1
          routeRows[2].OriginCityID=2;routeRows[2].DestinationCityID=1
          routeSignal();publish();checkDelivery()
          assert(openPanel())
          local old=offers()[2];assert(old.S==1 and not old.sSource);confirm()
          sendReception(2);publish()
          assert(#reception.views['0:2'].charged==2)
          local ack=receive('CAPITAL_CONFIRM')
          assert(not ack.accepted and ack.reason=='CAPITAL_QUOTE_STALE')
          assert(balance==1000 and #payments==0 and capitalWrites==0 and not signed)
          assert(openPanel())
          local q=offers()[2];assert(q.S==4 and q.sSource.cityID==4)
          local c=sign();assert(c.S==4 and c.sSource.cityID==4 and c.safe==q.safe)
          publish();publish();checkDelivery()
        """)

    def test_unchanged_terms_survive_unrelated_switch_during_confirmation(self):
        scenario().execute("""
          assert(openPanel())
          local q=offers()[2];confirm()
          switchCity(true)
          local c=finishSigning()
          assert(c.S==q.S and c.safe==q.safe and c.sSource.cityID==q.sSource.cityID)
          publish();publish();checkDelivery()
        """)

    def test_worker_loss_coalesced_with_switch_still_withdraws_commerce(self):
        scenario().execute("""
          -- This composition has no research, housing or great person effects.
          for _,name in ipairs({'ResearchInfrastructure','ResearchApply','Lv2GPP'})do
           shared[name]={AcceptFact=function()return true end}
          end
          assert(openPanel() and offers()[2].C==1.25)
          confirm()
          local domestic=net.DomesticProofRevision(0);local take=com.AcceptFact;local calls=0
          com.AcceptFact=function(e,...)
           assert(e.city==2 and e.causes.NETWORK_SWITCH and e.causes.NATIVE_WORKER_CHANGED)
           calls=calls+1;return take(e,...)
          end
          cities[2].workers=0
          assert(shared.NativeFacts.Workers({player=0,city=2},'NATIVE_WORKER_CHANGED'))
          sendReception(2)
          assert(shared.FactChanges.pending==1 and net.DomesticProofRevision(0)==domestic)
          assert(not com.TransactionCurrent(0,2))
          publish();publish();checkDelivery()
          assert(calls==1 and ownedGold(cities[2])==0 and com.TransactionCurrent(0,2))
          local ack=receive('CAPITAL_CONFIRM')
          assert(not ack.accepted and ack.reason=='CAPITAL_QUOTE_STALE')
          assert(balance==1000 and #payments==0 and capitalWrites==0 and not signed)
          assert(openPanel() and capital.views['0:2'].domains[2].quote.C==1)
        """)

    def test_pending_after_switch_uses_no_commerce_resample(self):
        scenario().execute("""
          local start=net.DomesticProofRevision(0)
          switchCity(true);switchCity(false)
          assert(net.DomesticProofRevision(0)==start)
          depthReads={};nativeReads={};identityReads={}
          holdPackets=true;routeSignal()
          assert(not net.TransactionCurrent(0) and not com.TransactionCurrent(0,2))
          assert(net.DomesticProofRevision(0)==start+1 and com.views['0:2'].domesticProofRevision==start+1)
          assert(com.views['0:2'].stage=='RETAINED' and ownedGold(cities[2])==18)
          assert(not next(depthReads) and not next(nativeReads) and not next(identityReads),'RESAMPLED_PENDING')
          holdPackets=false;deliver(requests);publish();publish();checkDelivery()
          assert(net.DomesticProofRevision(0)==start+2 and com.TransactionCurrent(0,2) and openPanel())
        """)

    def test_verified_route_loss_blocks_confirmation_before_commerce_delivery(self):
        # Force a sender/receiver interleave to test the write boundary.
        scenario().execute("""
          assert(openPanel());confirm()
          assert(table.remove(routeRows,1).OriginCityID==4);routeCount=#routeRows
          GP.TradeRouteActivityChanged.Fire(0,10);UP.TradeRouteActivityChanged.Fire(0,10)
          idle(2)
          assert(net.TransactionCurrent(0) and shared.FactChanges.pending>0)
          assert(com.views['0:2'].stage=='READY' and not com.TransactionCurrent(0,2))
          assert(ownedGold(cities[2])==18)
          local ack=receive('CAPITAL_CONFIRM')
          assert(not ack.accepted and ack.reason=='CAPITAL_COMMERCE_PENDING')
          assert(balance==1000 and #payments==0 and capitalWrites==0 and not signed)
          publish();publish();checkDelivery()
          assert(ownedGold(cities[2])==13 and com.TransactionCurrent(0,2))
        """)

    def test_unregistered_switch_superseded_by_another_city_keeps_owner_scope(self):
        # Inject a registration refusal before the second, independent change.
        scenario().execute("""
          local fc=shared.FactChanges;local emit=fc.EmitDerived;local b=net.players[0]
          local before=net.ProofRevision(0);local replacement
          local domestic=net.DomesticProofRevision(0)
          fc.EmitDerived=function()return nil end
          sendReception(3)
          assert(b.notificationIntent.event.cityID==3 and b.notificationIntent.event.revision==before+1)
          assert(net.DomesticProofRevision(0)==domestic)
          fc.EmitDerived=function(e)
           assert(net.DomesticProofRevision(0)==domestic+1 and not com.TransactionCurrent(0,2))
           replacement=e;return nil
          end
          sendReception(2);fc.EmitDerived=emit
          assert(b.notificationIntent.event==replacement and b.consumerError)
          assert(replacement.cityID==nil and replacement.cause=='NETWORK_PROOF_PUBLISHED')
          assert(replacement.revision==before+2 and replacement.evidence.proofRevision==before+2)
          assert(net.ProofRevision(0)==before+2 and not com.TransactionCurrent(0,2))
          net.Refresh(0);publish();checkDelivery()
          assert(not b.notificationIntent and not b.consumerError)
          assert(net.ProofRevision(0)==before+2 and net.DomesticProofRevision(0)==domestic+1)
          assert(reception.views['0:3'].enabled and reception.views['0:2'].enabled)
          assert(com.TransactionCurrent(0,2))
        """)

    def test_retry_registers_the_original_switch_without_advancing_proof(self):
        scenario().execute("""
          local fc=shared.FactChanges;local emit=fc.EmitDerived;local b=net.players[0]
          local before=net.ProofRevision(0);local domestic=net.DomesticProofRevision(0)
          fc.EmitDerived=function()return nil end
          sendReception(3);fc.EmitDerived=emit
          assert(b.notificationIntent.event.revision==before+1)
          net.Refresh(0);publish();checkDelivery()
          assert(not b.notificationIntent and not b.consumerError and net.ProofRevision(0)==before+1)
          assert(net.DomesticProofRevision(0)==domestic)
          assert(reception.views['0:3'].enabled and com.TransactionCurrent(0,2),'RETRIED_SWITCH_BLOCKED_CAPITAL')
        """)

    def test_normal_quote_signs_once(self):
        scenario().execute("""
          assert(openPanel())
          local q=offers()[2]
          assert(q.S==4 and q.sSource.cityID==4)
          local c=sign()
          assert(c.S==4 and c.sSource.cityID==4 and c.safe==q.safe)
          publish();publish();checkDelivery()
          assert(balance==750 and #payments==1)
        """)

    def test_delayed_route_loss_holds_gold_but_blocks_stale_confirmation(self):
        # Deliberate transport delay. No claim that the game uses this ordering.
        scenario().execute("""
          assert(openPanel())
          local before=offers()[2]
          assert(before.S==4 and before.sSource.cityID==4)
          confirm()
          local sent=requests;local costs=cities[1].present
          assert(costs.BUILDING_SPC_NETWORK_COST_CULTURE and costs.BUILDING_SPC_NETWORK_COST_INDUSTRY)
          holdPackets=true
          assert(table.remove(routeRows,1).OriginCityID==4);routeCount=#routeRows
          routeSignal()
          assert(requests==sent+1 and packets[requests].Count==2)
          assert(not net.TransactionCurrent(0) and not com.TransactionCurrent(0,2))
          assert(reception.views['0:1'].pending and #reception.views['0:1'].charged==2)
          assert(costs.BUILDING_SPC_NETWORK_COST_CULTURE and costs.BUILDING_SPC_NETWORK_COST_INDUSTRY)
          assert(ownedGold(cities[2])==18)
          local ack=receive('CAPITAL_CONFIRM')
          assert(not ack.accepted and ack.reason=='CAPITAL_QUOTE_STALE')
          assert(Controls.Confirm.disabled and not signed and capitalWrites==0)
          assert(#payments==0 and balance==1000 and ownedGold(cities[2])==18)
          checkDelivery()
          holdPackets=false;deliver(requests);publish();publish()
          assert(net.TransactionCurrent(0) and com.TransactionCurrent(0,2))
          assert(not reception.views['0:1'].pending and #reception.views['0:1'].charged==1)
          assert(not costs.BUILDING_SPC_NETWORK_COST_CULTURE and costs.BUILDING_SPC_NETWORK_COST_INDUSTRY)
          assert(ownedGold(cities[2])==13 and openPanel())
          local after=offers()[2]
          assert(after.S==1 and not after.sSource and after.safe<before.safe)
          local c=sign()
          assert(c.S==1 and not c.sSource and c.safe==after.safe)
          checkDelivery()
        """)

    def test_next_route_publication_allows_a_fresh_contract(self):
        self.check_unrelated_switch(new_signal=True)

    def check_unrelated_switch(self, *, turn_off=False, new_signal=False):
        vm = scenario()
        result = vm.execute("""
          local turnOff,newSignal=...
          assert(openPanel())
          local before=offers()
          local proof=net.ProofRevision(0)
          local domestic=net.DomesticProofRevision(0)
          local fingerprint=net.players[0].fingerprint
          local sent=requests
          Controls.Close.click()
          local audit,visits=com.Audit,0
          com.Audit=function(...)visits=visits+1;return audit(...)end
          local scans,writes=counts.route_scan,created+removed
          local stamp=com.views['0:2'].revision
          switchCity(true)
          if turnOff then switchCity(false)end
          assert(net.ProofRevision(0)==proof+(turnOff and 2 or 1))
          assert(net.DomesticProofRevision(0)==domestic and com.TransactionCurrent(0,2))
          assert(com.views['0:2'].revision==stamp and visits==0)
          assert(requests==sent and counts.route_scan==scans and created+removed==writes)
          local work={switch_audits=visits,switch_scans=counts.route_scan-scans,switch_writes=created+removed-writes}
          if newSignal then
           routeSignal()
           assert(requests==sent+1 and com.TransactionCurrent(0,2))
           assert(net.DomesticProofRevision(0)==domestic+2 and visits>0)
          end
          assert(openPanel() and eq(before,offers()))
          local idleAudits,idleRequests=visits,requests
          for i=1,100 do publish()end
          assert(visits==idleAudits and requests==idleRequests)
          Controls.Refresh.click()
          local refreshed=receive('CAPITAL_REFRESH')
          assert(refreshed.accepted and refreshed.canSign)
          Controls.Close.click()
          assert(openPanel())
          checkDelivery()
          assert(net.TransactionCurrent(0) and net.players[0].fingerprint==fingerprint)
          assert(ownedGold(cities[2])==18 and not signed and capitalWrites==0)
          assert(balance==1000 and #payments==0)
          local v=capital.views['0:2']
          local cv=com.views['0:2']
          assert(cv.stage=='READY' and cv.token==v.token and com.TransactionCurrent(0,2))
          local changes=shared.FactChanges
          assert(cv.factGeneration==changes.Generation(0,'COMMERCE'))
          for city,generation in pairs(cv.sourceGenerations)do
           assert(generation==changes.Generation(0,'COMMERCE',city))
          end
          work.network=net.ProofRevision(0);work.domestic=net.DomesticProofRevision(0)
          work.commerce=cv.domesticProofRevision;work.domains=#v.domains
          assert(work.commerce==work.domestic and eq(before,offers()))
          assert(sign().S==4)
          checkDelivery()
          return work
        """, turn_off, new_signal)
        measure(self.id(), dict(result.items()))

    def test_unrelated_reception_keeps_quotes(self):
        self.check_unrelated_switch()

    def test_same_turn_switch_back_keeps_quotes(self):
        self.check_unrelated_switch(turn_off=True)


if __name__ == '__main__':
    unittest.main()
