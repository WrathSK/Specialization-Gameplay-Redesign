"""5D.1. Actual Store, investment owners, capacity ticks and price reader in Lua 5.1.
Simulated cities, routes, district/worker facts, buildings, Treasury and event order.
A forced removal with no transfer tests the contract, not its native frequency.
"""
from itertools import product
import unittest
from unittest.mock import patch

from refactor_harness import ROOT, TrackedLua51, legacy_source_observation
from test_b241_capital import SETUP as CAPITAL
from test_b244_capital_storage import lua_value, plain
from test_b246_development import SETUP as DEVELOPMENT
from test_city_peaceful_acquisition import SETUP as TRANSFERS
import test_store_write_boundaries as cities


# Install the real capacity owner before the city fixture fires LoadScreenClose.
BOOT = """
include('RuntimeCore')
P.Observe=SPCP0.Observe
include('NativeFacts')
include('ManagementCapacity')
local init=SPCInvestmentAction.Start
local wrapped
SPCInvestmentAction.Start=function(P,shared)
 if Game.SetProperty~=wrapped then
  local set=Game.SetProperty
  wrapped=function(self,k,v)
   if k==SPCManagementCapacity.KEY..'0' then T.propsSet(k,v);return end
   return set(self,k,v)
  end
  Game.SetProperty=wrapped
 end
 Players[0].GetGovernors=function()return {GetGovernorPoints=function()return 24 end}end
 SPCNativeFacts.New(P,shared)
 pool=SPCManagementCapacity.Start(P,shared)
 return init(P,shared)
end
local watch=SPCFactChanges.New
SPCFactChanges.New=function(shared)
 local changes=watch(shared)
 Events.GameCoreEventPublishComplete.Add(function()
  shared.EffectiveFacts.WithPhase('FACT_PROPAGATION',function()changes.Flush()end)
 end)
 return changes
end
function publish()Events.GameCoreEventPublishComplete.Fire()end
function turn(n)T.turn(n);publish()end
"""

SCENARIO = """
local info=P.Info
P.Info=function(t,id)
 if id=='BUILDING_SPC_CAPITAL_ACCESS' then return {Index=id,BuildingType=id,InternalOnly=1}end
 return info(t,id)
end
function endpoint(c)
 return {owner=c:GetOwner(),id=c:GetID(),x=c:GetX(),y=c:GetY(),token=c.s.values.TOKEN}
end
origin=endpoint(source);target=endpoint(research);peer=endpoint(other)
function saved(x)return T.props()[SPCCityProgressionStore.RECORD..x.token]end
function funds()return SPCCapitalInvestmentModel.Decode(saved(origin).capital)end
function capital(domain)return funds().contracts[domain or 'DISTRICT_CAMPUS']end
function development(ref)
 return SPCDevelopmentInvestmentModel.Decode(saved(origin).development).contracts[(ref or target).token]
end
function both(mode)
 cap.Refresh(0,origin.id,true)
 assert(C.confirm(nil,mode or 'STABLE'),cap.lastRequest.reason)
 assert(capital().sSource.token==target.token)
 assert(open() and sign(),dev.lastRequest.reason);publish()
 assert(active() and moneyCalls==2 and capital().stage=='ACTIVE' and development().stage=='ACTIVE')
 assert(not shared.ErrorLog and not next(shared.FactChanges.errors))
end
function remove(c)
 local r=endpoint(c)
 local _,all=Players[0]:GetCities():Members()
 for i,x in ipairs(all)do if x==c then table.remove(all,i);break end end
 assert(not CityManager.GetCity(r.owner,r.id) and not CityManager.GetCityAt(r.x,r.y))
 assert(Map.GetPlot(r.x,r.y):IsCity()==false)
 Events.CityRemovedFromMap.Fire(r.owner,r.id)
 return r
end
function refound(old)
 local new=T.fresh(401,0);new.s.ref.x=old.x;new.s.ref.y=old.y;equip(new)
 local id,x,y=new:GetID(),old.x,old.y
 GameEvents.CityBuilt.Fire(0,id,x,y);Events.CityAddedToMap.Fire(0,id,x,y)
 Events.CityInitialized.Fire(0,id,x,y);Events.UnitActivate.Fire(0,9090,x,y,EventSubTypes.FOUND_CITY,false)
 local r=endpoint(new)
 assert(r.token and r.token~=old.token and saved(r).stage=='ACTIVE')
 assert(not saved(r).capital and not saved(r).development and not active(new))
 return new
end
function restart()
 local network,dc,commerce=shared.NetworkBridge,shared.DistrictCompleteness,shared.Commerce
 T.reload()
 shared.NetworkBridge=network;shared.DistrictCompleteness=dc
 shared.Commerce={TransactionCurrent=commerce.TransactionCurrent,views={}}
 for _,cur in Players[0]:GetCities():Members()do
  local k='0:'..cur:GetID()
  if cur:GetOwner()==0 then shared.Commerce.views[k]=commerce.views[k]end
 end
 SPCCapitalInvestment.Start(P,shared);cap=shared.CapitalInvestment
 SPCDevelopmentInvestmentRead.New(P);SPCDevelopmentInvestment.Start(P,shared);dev=shared.DevelopmentInvestment
 Events.LoadScreenClose.Fire();publish()
end
function confirmLoss(c,how)
 local old=remove(c);publish()
 assert(saved(old).stage=='ACTIVE','notice alone ended tenure')
 if how=='turn' then Events.PlayerTurnActivated.Fire(7)
 elseif how=='load' then restart()
 elseif how=='found' then refound(old)
 else error('unknown trigger')end
 assert(saved(old).stage=='DESTROYED')
end
function finish(c)
 c.markers[101]=true;GameEvents.OnBuildingConstructed.Fire(0,c:GetID(),101);publish()
end
"""


def runtime():
    with (legacy_source_observation(), patch.object(cities, 'LuaRuntime', TrackedLua51),
          patch.object(cities, 'instrument_store', lambda s: s)):
        vm = cities.fixture()
        vm.execute(BOOT)
        vm.globals().include('CapitalInvestment')
        vm.execute(CAPITAL)
        vm.execute(TRANSFERS.replace('T.start()', ''))
        vm.execute("""
          T.invest(other,60002)
          pool.Set(0,{[source:GetID()]=4,[other:GetID()]=4,[research:GetID()]=3})
          for i=1,4 do turn(1)end
          assert(T.control(source).active==4 and T.control(other).active==4)
        """)
        vm.globals().include('DevelopmentInvestment')
        vm.execute((ROOT / 'Mod/UI/DevelopmentInvestmentRead.lua').read_text())
        vm.execute(DEVELOPMENT)
        vm.execute(SCENARIO)
    return vm


class Destruction(unittest.TestCase):
    def test_destroyed_source_releases_survivor_for_another_actual_signing(self):
        for how in ('turn', 'found', 'load'):
            with self.subTest(how=how):
                runtime().execute("""
                  both();local paid=balance
                  assert(open(other) and view(other).options[1].reason=='DEVELOPMENT_TARGET_OCCUPIED')
                  confirmLoss(source,...)
                  assert(capital().stage=='TERMINATED' and development().stage=='TERMINATED')
                  assert(not active(),'surviving target still accelerated')
                  assert(balance==paid and moneyCalls==2)
                  assert(open(other) and view(other).options[1].canSign,'still occupied')
                  assert(sign(other,research) and active() and moneyCalls==3)
                  turn(1);restart();turn(10)
                  assert(active() and contract(other).stage=='ACTIVE' and moneyCalls==3)
                """, how)

    def test_destroyed_locked_source_and_target_end_once_without_payment(self):
        for how, mode in product(('turn', 'found', 'load'), ('STABLE', 'WIN', 'LOSS')):
            with self.subTest(how=how, mode=mode):
                runtime().execute("""
                  local how,mode=...
                  roll=mode=='LOSS' and .99 or 0
                  both(mode=='STABLE' and 'STABLE' or 'VENTURE')
                  local paid,draws,protection=balance,rolls,T.encode(funds().protection)
                  confirmLoss(research,how)
                  assert(capital().stage=='TERMINATED','locked source still active')
                  assert(development().stage=='TERMINATED','target still active')
                  assert(capital().reason=='CAPITAL_CITY_DESTROYED')
                  assert(development().reason=='DEVELOPMENT_CITY_DESTROYED')
                  local closed=T.encode({capital(),development()})
                  outgoing={other:GetID()};assert(open() and view().used==0)
                  turn(10);restart();turn(1)
                  assert(closed==T.encode({capital(),development()}))
                  assert(balance==paid and moneyCalls==2 and rolls==draws)
                  assert(protection==T.encode(funds().protection))
                """, how, mode)

    def test_uncertain_site_or_unconfirmed_write_cannot_end_contracts(self):
        for cause in ('present', 'plot_unknown', 'save_failed'):
            with self.subTest(cause=cause):
                runtime().execute("""
                  local cause=...
                  both();local before=T.encode({capital(),development()})
                  if cause=='present'then Events.CityRemovedFromMap.Fire(0,target.id)
                  else
                   remove(research)
                   if cause=='plot_unknown'then
                    local read=Map.GetPlot
                    Map.GetPlot=function(x,y)
                     if x==target.x and y==target.y then return {IsCity=function()return nil end}end
                     return read(x,y)
                    end
                   else T.failKey(T.key(research))end
                  end
                  networkFail=true;Events.PlayerTurnActivated.Fire(7);publish()
                  assert(saved(target).stage=='ACTIVE' and before==T.encode({capital(),development()}))
                  assert(active() and moneyCalls==2)
                """, cause)

    def test_handover_before_razing_keeps_original_exit_and_releases_once(self):
        for who in ('source', 'research'):
            with self.subTest(who=who):
                runtime().execute("""
                  local c=_G[...];both()
                  mapTransfer(c,3,990);final(c,CityTransferTypes.BY_GIFT,0)
                  assert(capital().stage=='TERMINATED' and development().stage=='TERMINATED')
                  local closed=T.encode({capital(),development()})
                  local count=effectWrites
                  local old=remove(c);Events.PlayerTurnActivated.Fire(7)
                  assert(saved(old).stage=='DESTROYED' and closed==T.encode({capital(),development()}))
                  assert(moneyCalls==2 and effectWrites==count)
                  turn(10);restart();assert(moneyCalls==2 and not active())
                """, who)

    def test_closed_investments_preserve_receipts_and_protection(self):
        for who in ('source', 'research'):
            with self.subTest(who=who):
                runtime().execute("""
                  local c=_G[...];roll=.99;both('VENTURE');finish(research);turn(10)
                  assert(capital().stage=='SETTLED' and development().stage=='COMPLETED')
                  local closed=T.encode({funds(),development()});local paid=balance
                  confirmLoss(c,'turn');restart();turn(10)
                  assert(closed==T.encode({funds(),development()}))
                  assert(moneyCalls==3 and paid==balance and rolls==1)
                """, who)

    def test_only_bound_contracts_close_and_siblings_still_settle(self):
        for first, load in product(('other', 'research'), (False, True)):
            with self.subTest(first=first, load=load):
                runtime().execute("""
                  local first,load=...
                  cap.Refresh(0,origin.id,true)
                  assert(C.confirm() and C.confirm('DISTRICT_THEATER','STABLE','culture'))
                  assert(not capital('DISTRICT_THEATER').sSource)
                  outgoing={target.id,peer.id}
                  assert(open() and sign(source,_G[first]))
                  assert(open() and sign(source,first=='research' and other or research))
                  publish();if load then restart()end
                  local survivor=T.encode({capital('DISTRICT_THEATER'),development(peer)})
                  local changes=effectWrites
                  confirmLoss(research,'turn')
                  assert(capital().stage=='TERMINATED' and development().stage=='TERMINATED')
                  assert(survivor==T.encode({capital('DISTRICT_THEATER'),development(peer)}))
                  assert(active(other) and effectWrites==changes and moneyCalls==4)
                  finish(other);turn(10);restart();turn(1)
                  assert(development(peer).stage=='COMPLETED' and not active(other))
                  assert(capital('DISTRICT_THEATER').stage=='SETTLED' and moneyCalls==5)
                  assert(not cap.error and not dev.error)
                """, first, load)

    def test_no_unrelated_lookup_or_early_credit_on_foreign_turn(self):
        vm = runtime()
        vm.execute("""
          both();cap.Refresh(0,peer.id,true)
          assert(C.confirm('DISTRICT_THEATER','STABLE','unrelated',other))
          local before=T.encode(T.record(other));remove(research);publish()
          local lookup=CityManager.GetCity;local reads={}
          CityManager.GetCity=function(pid,id)
           reads[id]=(reads[id] or 0)+1;return lookup(pid,id)
          end
          Events.PlayerTurnActivated.Fire(7)
          assert(reads[origin.id] and not reads[peer.id] and not reads[target.id])
          assert(before==T.encode(T.record(other)) and moneyCalls==3)
          assert(capital().stage=='TERMINATED' and development().stage=='TERMINATED')
          assert(not shared.ErrorLog and not cap.error and not dev.error)
          turn(10);assert(C.contract('DISTRICT_THEATER',other).stage=='SETTLED' and moneyCalls==4)
        """)

    def test_shared_lock_reaches_both_sources_and_a_second_loss_in_same_turn(self):
        runtime().execute("""
          both();cap.Refresh(0,peer.id,true)
          assert(C.confirm(nil,'STABLE','second',other))
          outgoing={origin.id};assert(open(other) and sign(other,source))
          assert(active(source) and active(research))
          confirmLoss(research,'turn')
          assert(capital().stage=='TERMINATED' and C.contract(nil,other).stage=='TERMINATED')
          assert(contract(other,source).stage=='ACTIVE' and active(source))
          confirmLoss(source,'found')
          assert(contract(other,source).stage=='TERMINATED' and moneyCalls==4)
          restart();turn(10);assert(moneyCalls==4 and not dev.error and not cap.error)
        """)

    def test_source_is_also_a_target_and_failed_withdrawal_cannot_free_it(self):
        for fail in (False, True):
            with self.subTest(fail=fail):
                runtime().execute("""
                  both();outgoing={origin.id}
                  assert(open(other) and sign(other,source))
                  removeFail=...
                  confirmLoss(source,'turn')
                  assert(contract(other,source).stage=='TERMINATED')
                  assert(development().stage=='TERMINATED' and active()==removeFail)
                  outgoing={target.id}
                  if removeFail then
                   assert(dev.error=='DEVELOPMENT_EFFECT_UNCONFIRMED')
                   assert(dev.reconcileFailure.sourceToken==origin.token and dev.reconcileFailure.city==origin.id)
                   assert(open(other) and view(other).options[1].reason=='DEVELOPMENT_TARGET_OCCUPIED')
                   assert(not sign(other,research) and moneyCalls==3)
                   removeFail=false;turn(1)
                  end
                  assert(not active() and open(other) and sign(other,research))
                  assert(moneyCalls==4 and active())
                """, fail)

    def test_after_return_the_last_local_id_triggers_both_exits(self):
        runtime().execute("""
          mapTransfer(research,3,990);final(research,CityTransferTypes.BY_GIFT,0)
          mapTransfer(research,0,540);final(research,CityTransferTypes.BY_GIFT,3)
          local old=target;target=endpoint(research)
          assert(target.token==old.token and target.id~=old.id)
          networkSources.DISTRICT_CAMPUS={target.id};outgoing={target.id}
          pool.Set(0,{[origin.id]=4,[peer.id]=4,[target.id]=3});turn(4)
          both();confirmLoss(research,'turn')
          assert(saved(target).destroyed.from.cityID==540)
          assert(capital().stage=='TERMINATED' and development().stage=='TERMINATED')
          assert(moneyCalls==2 and not cap.error and not dev.error)
        """)

    def test_separate_lua_session_before_removal_pending_and_confirmed(self):
        # Only saved properties, the surviving marker and balance cross VMs.
        for who, when in product(('source', 'research'), ('before', 'pending', 'confirmed')):
            with self.subTest(who=who, when=when):
                warm = runtime()
                warm.execute("roll=.99;both('VENTURE')")
                if when != 'before':
                    warm.execute('remove(_G[...]);publish()', who)
                if when == 'confirmed':
                    warm.execute('Events.PlayerTurnActivated.Fire(7)')
                cold = runtime()
                cold.globals().balance = warm.eval('balance')
                cold.execute("""
                  local who,when,values,carrier=...
                  if when~='before'then
                   local _,all=Players[0]:GetCities():Members()
                   for i,c in ipairs(all)do if c==_G[who]then table.remove(all,i);break end end
                  end
                  for k,v in pairs(values)do T.propsSet(k,v)end
                  if when=='before' or who=='source'then
                   research.markers.BUILDING_SPC_DEVELOPMENT_DISTRICT_CAMPUS=carrier
                  end
                  restart()
                  if when=='before'then
                   assert(capital().stage=='ACTIVE' and development().stage=='ACTIVE' and active())
                   confirmLoss(_G[who],'turn')
                  end
                  assert(capital().stage=='TERMINATED' and development().stage=='TERMINATED')
                  assert(who~='source' or not active())
                  assert(funds().protection['0']==1 and not cap.error and not dev.error)
                  turn(10);assert(moneyCalls==0 and rolls==0)
                """, who, when, lua_value(cold, plain(warm.eval('T.props()'))), warm.eval('active()'))
                self.assertEqual(cold.eval('balance'), warm.eval('balance'))

    def test_failed_credit_owner_does_not_block_independent_development_owner(self):
        runtime().execute("""
          cap.Refresh(0,origin.id,true);assert(C.confirm())
          assert(open(other) and sign(other,research));publish()
          T.failKey(T.key(source));confirmLoss(research,'turn')
          assert(cap.reconcileFailure.city==origin.id)
          assert(cap.reconcileFailure.errorCode=='STORE_WRITE_UNCONFIRMED')
          assert(capital().stage=='ACTIVE' and contract(other,research).stage=='TERMINATED')
          T.failKey(nil);restart();turn(10)
          assert(capital().stage=='TERMINATED' and moneyCalls==2)
        """)

    def test_reserved_destruction_duties_survive_a_late_start_failure(self):
        for fail in (False, True):
            with self.subTest(fail=fail):
                runtime().execute("""
                  local fail=...
                  both()
                  local network,dc,commerce=shared.NetworkBridge,shared.DistrictCompleteness,shared.Commerce
                  T.reload();shared.NetworkBridge=network;shared.DistrictCompleteness=dc;shared.Commerce=commerce
                  include('RuntimeComposition')
                  local app=SPCRuntimeComposition.New(shared)
                  for _,name in ipairs({'CapitalInvestment','DevelopmentInvestment'})do app.RequireCleanup(name,name,name,name)end
                  assert(app.Run('CapitalInvestment',{},{'CapitalInvestment'},function()
                   SPCCapitalInvestment.Start(P,shared)
                   if fail then error('AFTER_REGISTRATION')end
                  end)==not fail)
                  assert(app.Run('DevelopmentInvestment',{},{'DevelopmentInvestment'},function()
                   SPCDevelopmentInvestmentRead.New(P);SPCDevelopmentInvestment.Start(P,shared)
                  end))
                  assert(app.Complete()==(fail and 1 or 0))
                  cap=shared.CapitalInvestment;dev=shared.DevelopmentInvestment
                  Events.LoadScreenClose.Fire();publish()
                  confirmLoss(research,'found')
                  assert(development().stage=='TERMINATED' and moneyCalls==2)
                  if fail then
                   local e=shared.ErrorLog.entries[1]
                   assert(e.label=='Store:destroy:CapitalInvestment:'..target.token and e.text:find('CLEANUP_OWNER_UNAVAILABLE CapitalInvestment'))
                   assert(capital().stage=='ACTIVE' and not cap)
                  else assert(capital().stage=='TERMINATED' and not shared.ErrorLog)end
                """, fail)
