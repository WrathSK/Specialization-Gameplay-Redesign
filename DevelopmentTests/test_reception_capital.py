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
 if c:GetID()==2 then return {value=SPCCapitalInvestmentModel.Copy(signed)}end
 return {}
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
local action=SPCNetworkReceptionUI.New(P,function(pid,op,p)
 assert(pid==0 and op==1 and p.OnStart=='SPC_SetNetworkReception' and p.CityID==3)
 GameEvents[p.OnStart].Fire(pid,p)
end,nil,observer)
local investment=SPCCapitalInvestmentUI.New(P,nil,observer)
function switchCity(enabled)
 local q={City=cities[3],ProjectItems={}}
 action.Items(q)
 assert(#q.ProjectItems==1 and not q.ProjectItems[1].Disabled)
 assert(action.Before(q.City,q.ProjectItems[1],false)==false)
 assert(not reception.requestError,reception.requestError)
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
function sign()
 confirm()
 local ack=receive('CAPITAL_CONFIRM')
 assert(ack.accepted,ack.reason)
 assert(#payments==1 and payments[1]==-250 and balance==750)
 local c=assert(signed.contracts.DISTRICT_THEATER)
 assert(c.stage=='ACTIVE' and c.principal==250 and c.mode=='STABLE')
 return c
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


def scenario():
    with (legacy_source_observation(), patch.object(network, 'LuaRuntime', TrackedLua51),
          patch.object(commerce, 'network_fixture', lambda: network.fixture(ready=False))):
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
                include('UI/CapitalInvestmentUI' if name == 'CapitalInvestmentUI' else name)

        vm.globals().include = panel_include
        vm.execute((ROOT / 'Mod/UI/NetworkReceptionUI.lua').read_text())
        vm.execute((ROOT / 'Mod/UI/CapitalInvestmentPanel.lua').read_text())
        vm.execute(ACTIONS)
        vm.execute('Events=GP;GP.LoadScreenClose.Fire();UP.LoadScreenClose.Fire();publish();publish()')
        vm.execute('checkDelivery();setUpCommerce()')
        return vm


class ReceptionCapital(unittest.TestCase):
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
          local sent=requests
          holdPackets=true
          assert(table.remove(routeRows,1).OriginCityID==4);routeCount=#routeRows
          routeSignal()
          assert(requests==sent+1 and packets[requests].Count==2)
          assert(not net.TransactionCurrent(0) and not com.TransactionCurrent(0,2))
          assert(ownedGold(cities[2])==18)
          local ack=receive('CAPITAL_CONFIRM')
          assert(not ack.accepted and ack.reason=='CAPITAL_QUOTE_STALE')
          assert(Controls.Confirm.disabled and not signed and capitalWrites==0)
          assert(#payments==0 and balance==1000 and ownedGold(cities[2])==18)
          checkDelivery()
          holdPackets=false;deliver(requests);publish();publish()
          assert(net.TransactionCurrent(0) and com.TransactionCurrent(0,2))
          assert(ownedGold(cities[2])==13 and openPanel())
          local after=offers()[2]
          assert(after.S==1 and not after.sSource and after.safe<before.safe)
          local c=sign()
          assert(c.S==1 and not c.sSource and c.safe==after.safe)
          checkDelivery()
        """)

    def test_next_route_publication_allows_a_fresh_contract(self):
        self.check_unrelated_switch(new_signal=True)

    def check_unrelated_switch(self, *, turn_off=False, new_signal=False, code=None):
        vm = scenario()
        ready, network_revision, commerce_revision, domains = vm.execute("""
          local turnOff,newSignal=...
          assert(openPanel())
          local before=offers()
          local proof=net.ProofRevision(0)
          local fingerprint=net.players[0].fingerprint
          local sent=requests
          Controls.Close.click()
          switchCity(true)
          if turnOff then switchCity(false)end
          if newSignal then
           routeSignal()
           assert(requests==sent+1 and com.TransactionCurrent(0,2))
          end
          local first=openPanel()
          for i=1,100 do publish()end
          Controls.Refresh.click()
          local refreshed=receive('CAPITAL_REFRESH')
          assert(refreshed.accepted)
          Controls.Close.click()
          local reopened=openPanel()
          checkDelivery()
          assert(net.TransactionCurrent(0) and net.players[0].fingerprint==fingerprint)
          assert(ownedGold(cities[2])==18 and not signed and capitalWrites==0)
          assert(balance==1000 and #payments==0)
          local v=capital.views['0:2']
          local cv=com.views['0:2']
          local revision=net.ProofRevision(0)
          if first and reopened then
           assert(refreshed.canSign and com.TransactionCurrent(0,2))
           assert(eq(before,offers()))
           assert(sign().S==4)
           checkDelivery()
          else
           -- Only the diagnosed C2 signature can reach the registered failure.
           -- The success path above makes no assumption about revision policy.
           assert(not first and not reopened and Controls.Confirm.disabled)
           assert(requests==sent and revision>proof and cv.networkProofRevision==proof)
           assert(cv.stage=='READY' and cv.token==v.token and not com.TransactionCurrent(0,2))
           local changes=shared.FactChanges
           assert(cv.factGeneration==changes.Generation(0,'COMMERCE'))
           for city,generation in pairs(cv.sourceGenerations)do
            assert(generation==changes.Generation(0,'COMMERCE',city))
           end
           assert(v.stage=='HELD' and v.reason=='CAPITAL_COMMERCE_PENDING' and #v.domains==0)
           assert(v.failure.errorCode==v.reason and refreshed.reason==v.reason and capital.lastRequest.reason==v.reason)
          end
          return reopened,revision,cv.networkProofRevision,#v.domains
        """, turn_off, new_signal)
        measure(self.id(), dict(ready=ready, network=network_revision,
                                commerce=commerce_revision, domains=domains))
        self.assertIsInstance(ready, bool)
        self.assertTrue(ready, code)

    def test_unrelated_reception_keeps_quotes(self):
        self.check_unrelated_switch(code='C2_ENABLE_BLOCKS_CAPITAL')

    def test_same_turn_switch_back_keeps_quotes(self):
        self.check_unrelated_switch(turn_off=True, code='C2_SWITCH_BACK_BLOCKS_CAPITAL')


if __name__ == '__main__':
    unittest.main()
