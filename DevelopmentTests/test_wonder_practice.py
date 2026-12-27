"""5E. Production history, Store, capacity, bindings, study and Crew in Lua 5.1.
City, queue, building and event inputs are simulated. A forced exception is a
contract check, with no inference about native incidence or production spent.
"""
from itertools import product
import unittest
from unittest.mock import patch

from refactor_harness import ROOT, TrackedLua51, legacy_source_observation
from test_b244_capital_storage import lua_value, plain
from test_b236_crews import SETUP as CREWS
from test_city_peaceful_acquisition import SETUP as TRANSFERS
from test_industry_history import SETUP as HISTORY
from test_investment_destruction import BOOT
import test_store_write_boundaries as cities


# Only the synthetic catalogue and test bootstrap change. Gameplay registers
# the Crew event listeners before history and Standardization, then binds facts.
HISTORY_START = ('SPCIndustryHistory.Start(P,shared,out.IndustryHistory);'
                 'SPCStandardization.Start(P,shared,out.Standardization)')
CATALOGUE = (HISTORY.replace('for i=1,4 do', 'for i=1,6 do')
             .replace('elseif i~=4 then row.PrereqTech', 'else row.PrereqTech')
             .replace(HISTORY_START, 'function startHistory() '+HISTORY_START+' end'))
SETUP = """
function install()
 C.install()
 local get=P.Info
 P.Info=function(t,k)
  if t=='Buildings' and k=='BUILDING_SPC_ENGINEERING_STUDY_ACCESS'then return {Index=206,InternalOnly=1}end
  if t=='Projects' and (k==106 or k=='PROJECT_SPC_ENGINEERING_STUDY')then
   return {Index=106,Hash=106,ProjectType='PROJECT_SPC_ENGINEERING_STUDY'}
  end
  return get(t,k)
 end
 Game.GetLocalPlayer=function()return 0 end
 SPCCrewProjects.Start(P,shared)
 startHistory()
 SPCEngineeringStudyProjects.Start(P,shared)
 crew=shared.CrewProjects;h=shared.IndustryHistory;study=shared.EngineeringStudy
 crew.BindPermanentWrites()
 -- Only unrelated consumers are doubles. Register the actual topic filters.
 for _,name in ipairs({'Lv2Housing','Lv2GPP','ResearchSupport','Lv3Support','Lv3Effects','IndustrySupport',
   'ResearchInfrastructure','ResearchCross','ResearchApply','ResearchChair','ResearchExchange',
   'CultureAesthetic','CultureMeaning','CultureInspiration','CultureInsightsTourism','DialogueEffects',
   'StandardizationEffects','CultureNetwork'})do
  shared[name]={AcceptFact=function()return true end,Audit=function()end}
 end
 for _,name in ipairs({'Commerce','CapitalInvestment','DevelopmentInvestment','ResearchTraditionEffects'})do
  shared[name]={AcceptFact=function(e)return shared.FactChanges.Receipt(e,'IRRELEVANT','OTHER_DOMAIN')end}
 end
 SPCFactConsumerBindings.New(shared)
 Events.LoadScreenClose.Fire();publish()
end
function city(i,level)
 local a=H.city(i);a.buildings[10]=true
 local q=C.queue(a)
 function q:CurrentlyBuilding()return self.target or 'NONE'end
 function q:GetSize()return self.target and 1 or 0 end
 function q:GetCurrentProductionTypeHash()return self.target and 106 or 0 end
 function q:FinishProgress()
  self.target=nil;Events.CityProductionChanged.Fire(0,a:GetID());Events.CityProjectCompleted.Fire(0,a:GetID(),106)
 end
 H.district(a,'DISTRICT_INDUSTRIAL_ZONE',true)
 for j=1,level-1 do T.invest(a,35000+10*i+j)end
 pool.Set(0,{[a:GetID()]=4})
 for _=1,4 do turn(1)end
 assert(T.control(a).active==level and T.control(a).specialization=='INDUSTRY')
 assert(not h.NeedsReconcile(a))
 return a
end
function key(a)return '0:'..a:GetID()end
function view(a)return assert(crew.views[key(a)],crew.errors[key(a)])end
function order(a)return a:GetProperty(SPCCrewModel.ORDER_PROPERTY).orders[1]end
function failBinding(a,index,mode)
 local store=shared.CityProgressionStore;local original=store.HistoricalReference
 local native=a.GetProperty
 if mode=='marker'then
  a.GetProperty=function(o,k)if k~=SPCCityIdentityRead.Keys.TOKEN then return native(o,k)end end
 else
  store.HistoricalReference=function()error('TEST_BIND_'..index,0)end
 end
 H.wonder(a,index)
 store.HistoricalReference=original;a.GetProperty=native
end
function failHistoryRead()
 local f=shared.CityProgressionStore;local reference,read=f.HistoricalReference,h.Read
 local inside=false
 f.HistoricalReference=function(...)
  if inside then error('TEST_PRACTICE_READ',0)end
  return reference(...)
 end
 h.Read=function(...)inside=true;local r=read(...);inside=false;return r end
 return function()h.Read=read;f.HistoricalReference=reference end
end
function logged(pattern)
 for _,row in ipairs(shared.ErrorLog and shared.ErrorLog.entries or {})do
  if row.text:find(pattern,1,true)then return true end
 end
 return false
end
function watch()
 notices={};visits={};credits=0;inventories=0
 local emit=shared.FactChanges.Emit
 shared.FactChanges.Emit=function(e)
  notices[e.topic or '-']=(notices[e.topic or '-'] or 0)+1
  return emit(e)
 end
 local read=ExposedMembers.SPC_CrewNativeRead
 ExposedMembers.SPC_CrewNativeRead=function(pid,id)
  visits[id]=(visits[id] or 0)+1;return read(pid,id)
 end
 local inventory=crew.Inventory
 crew.Inventory=function(pid)inventories=inventories+1;return inventory(pid)end
 local changed=study.CreditChanged
 study.CreditChanged=function(pid)credits=credits+1;return changed(pid)end
end
function checkHealth()
 assert(not next(shared.FactChanges.errors) and not next(shared.FactBindings.errors))
 assert(not crew.busy and not next(crew.errors) and not shared.OwnershipFailures)
end
install()
c=city(1,level)
"""


def runtime(level=4, observer='absent'):
    with (legacy_source_observation(), patch.object(cities, 'LuaRuntime', TrackedLua51),
          patch.object(cities, 'instrument_store', lambda text: text)):
        vm = cities.fixture()
        vm.execute(BOOT.replace('changes.Flush()', 'changes.Flush();if shared.FactBindings then shared.FactBindings.Flush()end '))
        for name in ('StandardizationCatalog', 'Standardization', 'IndustryHistory',
                     'CrewProjects', 'EngineeringStudyProjects', 'FactConsumerBindings'):
            vm.globals().include(name)
        vm.execute((ROOT / 'Mod/UI/CrewProjectUI.lua').read_text())
        vm.execute(CATALOGUE)
        vm.globals().level = level
        vm.execute("""
          local mode=...
          observations=0
          H.start(function(P,out)
           if mode~='absent'then
            out.IndustryHistory=function(stage,row)
             observations=observations+1
             if mode=='throw'then row.reason='CHANGED';error('OPTIONAL_THROW',0)end
            end
           end
          end)
        """, observer)
        vm.execute(CREWS + TRANSFERS.replace('T.start()', '') + SETUP)
        return vm


class WonderPractice(unittest.TestCase):
    def test_three_thresholds_and_duplicate_native_events(self):
        for initial, old, new in ((0, 150, 140), (2, 140, 130), (5, 130, 120)):
            for fault in ('none', 'marker', 'throw'):
                with self.subTest(initial=initial, fault=fault):
                    runtime().execute("""
                      local initial,old,new,fault=...
                      for i=1,initial do H.wonder(c,i)end
                      publish();assert(view(c).ratio==old)
                      watch()
                      local i=initial+1
                      if fault=='none'then H.wonder(c,i)else failBinding(c,i,fault)end
                      H.wonder(c,i);publish()
                      local receipt=H.props().records['BUILDING_WONDER_'..i]
                      assert(notices.WONDER_CREDIT==1 and credits==1 and not notices.WONDER_PRACTICE)
                      assert(h.Credit(0).known and h.Credit(0).E==(initial==0 and 1 or 2))
                      assert(study.views[key(c)].E==h.Credit(0).E and c.buildings[206])
                      if fault=='none'then
                       assert(receipt.token==T.record(c).base.token and not h.firstFailure and not h.NeedsReconcile(c))
                      else
                       assert(not receipt.token and H.props().coverage=='COMPLETE')
                       assert(C.reserve(c,1,old).error=='CREW_N_UNKNOWN','old price admitted')
                       assert(C.reserve(c,1,new).error=='CREW_N_UNKNOWN','unproved price admitted')
                       assert(not c:GetProperty(SPCCrewModel.ORDER_PROPERTY))
                       assert(H.read(c).N==initial and H.read(c).cityState=='UNKNOWN' and h.NeedsReconcile(c))
                       assert(not view(c).ratio and not crew.errors[key(c)])
                       local cause=fault=='marker' and 'PROGRESSION_BINDING_UNAVAILABLE' or 'TEST_BIND_'..i
                       assert(h.firstFailure.stage=='BIND' and h.firstFailure.detail:find(cause,1,true) and logged(cause))
                       assert(h.firstFailure.city==c:GetID() and h.firstFailure.building==100+i)
                       shared.Standardization.Refresh(0,c:GetID());publish()
                       assert(notices.WONDER_PRACTICE==1 and credits==1 and not h.NeedsReconcile(c))
                       assert(not H.props().records['BUILDING_WONDER_'..i].token,'rewrote completion owner')
                      end
                      assert(view(c).N==i and view(c).ratio==new and H.read(c).cityState=='RECONCILED')
                      C.begin(c,1,new);assert(order(c).stage=='QUEUED' and order(c).price==260*new/100)
                      checkHealth()
                    """, initial, old, new, fault)

    def test_local_union_wakes_only_crew_for_changed_city(self):
        runtime().execute("""
          local other=city(2,4)
          local foreign=H.city(3,true)
          watch()
          H.wonder(foreign,5);publish()
          assert(not next(visits) and credits==0 and not next(notices))
          -- Simulate the legal single-city current-building union independently
          -- of a player completion. It supplies N, never national credit.
          c.buildings[101]=true
          assert(h.Reconcile(0,c));publish()
          assert(view(c).ratio==140 and view(other).ratio==150,'sync did not reach Crew')
          assert(notices.WONDER_PRACTICE==1 and not notices.WONDER_CREDIT and credits==0)
          assert(h.Credit(0).E==0 and not c.buildings[206])
          assert(not h.Reconcile(0,c))
          for _=1,10 do publish()end
          assert(notices.WONDER_PRACTICE==1 and visits[c:GetID()]==1 and not visits[other:GetID()])
          assert(inventories==1)
          c.buildings[102]=true;other.buildings[103]=true
          assert(h.Reconcile(0,c) and h.Reconcile(0,other));publish()
          assert(view(c).N==2 and view(other).N==1 and inventories==2 and credits==0)
          assert(notices.WONDER_PRACTICE==3 and visits[c:GetID()]==2 and visits[other:GetID()]==1)
          checkHealth()
        """)

    def test_unknown_does_not_reprice_or_hide_paid_resume(self):
        runtime().execute("""
          local p=C.begin(c,1,150);local q=c:GetBuildQueue()
          q.progressByProject[p]=50;q.items={};crew.Refresh(0,c:GetID())
          local serial=order(c).serial
          ExposedMembers.SPC_P0=shared
          local native=ExposedMembers.SPC_CrewNativeRead
          local ui=SPCCrewProjectUI.New(P)
          ExposedMembers.SPC_CrewNativeRead=native
          failBinding(c,1);publish()
          local data={City=c,ProjectItems={{Type=p,Name='Old'},{Type=SPCCrewModel.Project(2,150),Name='New'}}}
          ui.Items(data)
          assert(#data.ProjectItems==1 and data.ProjectItems[1].SPC_CrewRetained and not data.ProjectItems[1].Disabled)
          assert(view(c).paused==1 and view(c).occupied==1 and view(c).startable[p])
          assert(C.reserve(c,2,150).error=='CREW_N_UNKNOWN')
          assert(crew.Describe(0,c):find('奇观',1,true))
          C.begin(c,1,150);assert(order(c).stage=='QUEUED' and order(c).serial==serial)
          shared.Standardization.Refresh(0,c:GetID());publish()
          assert(order(c).price==390 and q.progressByProject[p]==50 and view(c).ratio==140)
          C.complete(c,p);assert(C.calls==1 and C.count(c)==1)
          C.begin(c,1,140);assert(order(c).price==364 and order(c).serial~=serial)
          checkHealth()
        """)

    def test_failed_receipt_write_holds_history_but_preserves_paid_order(self):
        runtime().execute("""
          local p=C.begin(c,1,150);local q=c:GetBuildQueue()
          q.progressByProject[p]=50;q.items={};crew.Refresh(0,c:GetID())
          local serial=order(c).serial;local writes=h.writes
          -- Drop exactly the completion, leaving the coverage downgrade writable.
          local save=Game.SetProperty
          Game.SetProperty=function(o,k,v)
           if k==SPCIndustryHistory.KEY then Game.SetProperty=save;return end
           return save(o,k,v)
          end
          watch();H.wonder(c,1);publish()
          assert(not h.ready and h.coverageHeld and H.props().coverage=='UNAVAILABLE')
          assert(h.firstFailure.stage=='COMPLETION' and h.error=='IH_WRITE_UNCONFIRMED')
          assert(h.writes==writes and not next(H.props().records) and not notices.WONDER_CREDIT)
          assert(not view(c).ratio and view(c).startable[p] and view(c).occupied==1)
          assert(C.reserve(c,2,150).error=='CREW_N_UNKNOWN')
          C.begin(c,1,150)
          assert(order(c).serial==serial and order(c).price==390 and q.progressByProject[p]==50)
          C.complete(c,p);assert(C.calls==1 and C.count(c)==1)
          checkHealth()
        """)

    def test_partial_proof_does_not_clear_a_second_gap(self):
        runtime().execute("""
          watch()
          failBinding(c,1);failBinding(c,2);c.buildings[102]=nil;publish()
          assert(h.firstFailure.detail=='TEST_BIND_1' and logged('TEST_BIND_2'))
          assert(h.Reconcile(0,c));publish()
          assert(H.read(c).N==1 and H.read(c).cityState=='UNKNOWN' and not view(c).ratio)
          assert(not h.NeedsReconcile(c) and notices.WONDER_PRACTICE==1)
          assert(not h.Reconcile(0,c));publish()
          assert(notices.WONDER_PRACTICE==1 and C.reserve(c,1,140).error=='CREW_N_UNKNOWN')
          c.buildings[102]=true;assert(h.Reconcile(0,c));publish()
          assert(view(c).N==2 and view(c).ratio==140 and notices.WONDER_PRACTICE==2)
          assert(credits==1 and notices.WONDER_CREDIT==2 and h.Credit(0).E==1)
          checkHealth()
        """)

    def test_unproven_history_is_local_and_not_polled(self):
        runtime().execute("""
          local other=city(2,4);local third=city(3,3)
          local scans=0;local read=P.HasBuilding
          P.HasBuilding=function(b,id)
           if id>=101 and id<=106 then scans=scans+1 end
           return read(b,id)
          end
          failBinding(c,1);c.buildings[101]=nil
          failBinding(third,2);publish()
          assert(h.NeedsReconcile(c) and h.NeedsReconcile(third) and not h.NeedsReconcile(other))
          assert(not view(c).ratio and view(other).ratio==150 and view(third).ratio==150)
          C.begin(third,1,150);assert(order(third).price==390)
          turn(1);assert(scans==12 and not h.NeedsReconcile(c))
          assert(not view(c).ratio and H.read(c).cityState=='UNKNOWN' and h.Credit(0).known)
          for _=1,3 do turn(1);publish()end
          assert(scans==12,'repeated scans without evidence')
          -- A later real completion cannot clear the first gap.
          H.wonder(c,3);publish()
          assert(H.read(c).N==1 and not view(c).ratio and h.Credit(0).E==2)
          assert(C.reserve(c,1,140).error=='CREW_N_UNKNOWN' and not h.NeedsReconcile(c))
          c.buildings[101]=true;assert(h.Reconcile(0,c));publish()
          assert(view(c).N==2 and view(c).ratio==140 and h.firstFailure.detail=='TEST_BIND_1')
          checkHealth()
        """)

    def test_direct_read_failure_and_equal_value_recovery(self):
        runtime().execute("""
          H.wonder(c,1);publish();watch()
          local restore=failHistoryRead()
          local before=T.encode(H.props())
          local report=H.read(c)
          assert(report.cityState=='FAILED' and report.N==nil and report.E==1 and not h.NeedsReconcile(c))
          assert(h.Describe(0,c):find('城市身份读取失败',1,true) and not h.NeedsReconcile(c))
          crew.Refresh(0,c:GetID())
          restore()
          assert(not view(c).ratio and not crew.errors[key(c)] and logged('TEST_PRACTICE_READ'))
          assert(h.firstFailure.stage=='READ' and h.NeedsReconcile(c))
          assert(not h.Reconcile(0,c),'no addition expected');publish()
          assert(T.encode(H.props())==before and notices.WONDER_PRACTICE==1)
          assert(view(c).ratio==140 and view(c).N==1 and credits==0)
          assert(not h.Reconcile(0,c));publish()
          assert(notices.WONDER_PRACTICE==1 and not h.NeedsReconcile(c))
          checkHealth()
        """)

    def test_read_failure_is_not_a_recurring_trigger(self):
        for mode in ('persistent', 'already_current', 'already_proven'):
            with self.subTest(mode=mode):
                runtime().execute("""
                  local mode=...
                  if mode=='already_proven'then
                   c.buildings[101]=true;assert(h.Reconcile(0,c));publish()
                   watch();failBinding(c,1);publish()
                   assert(view(c).ratio==140 and notices.WONDER_CREDIT==1)
                   assert(not h.NeedsReconcile(c))
                  else
                   watch();local restore=failHistoryRead()
                   crew.Refresh(0,c:GetID());assert(h.NeedsReconcile(c))
                   if mode=='already_current'then
                    restore();crew.Refresh(0,c:GetID())
                    assert(view(c).ratio==150 and not h.NeedsReconcile(c))
                   end
                  end
                  for _=1,4 do turn(1)end
                  assert(not notices.WONDER_PRACTICE and not h.NeedsReconcile(c))
                  if mode=='persistent'then
                   assert(not view(c).ratio and visits[c:GetID()]==1)
                  end
                  checkHealth()
                """, mode)

    def test_fresh_vm_uses_existing_receipt_and_only_positive_city_evidence(self):
        for present, observer in product((True, False), ('absent', 'throw')):
            with self.subTest(present=present, observer=observer):
                warm = runtime(observer=observer)
                saved = warm.execute("""
                  failBinding(c,1);publish()
                  if not (...)then c.buildings[101]=nil end
                  return {props=T.props(),s=c.s,buildings=c.buildings}
                """, present)
                cold = runtime(observer=observer)
                cold.execute("""
                  local saved,present=...
                  for k,v in pairs(saved.props)do T.propsSet(k,v)end
                  c.s=saved.s;c.buildings=saved.buildings
                  H.reload();install()
                  assert(not H.props().records.BUILDING_WONDER_1.token)
                  assert(h.Credit(0).known and h.Credit(0).E==1 and c.buildings[206])
                  if present then assert(view(c).N==1 and view(c).ratio==140)
                  else assert(not view(c).ratio and H.read(c).cityState=='UNKNOWN')end
                  local before=T.encode(H.props());H.wonder(c,1);publish()
                  assert(T.encode(H.props())==before and not h.NeedsReconcile(c))
                  checkHealth()
                """, lua_value(cold, plain(saved)), present)

    def test_transfer_and_destruction_use_permanent_identity(self):
        for path in ('transfer', 'return_unproven', 'destroy'):
            with self.subTest(path=path):
                runtime().execute("""
                  local k=T.key(c);local id=c:GetID();local token=view(c).source
                  failBinding(c,1);publish()
                  if (...)~='destroy'then
                   if (...)=='return_unproven'then c.buildings[101]=nil end
                   mapTransfer(c,3,451);final(c,CityTransferTypes.BY_GIFT,0);publish()
                   assert(T.props()[k].stage=='HELD_TRANSFER')
                   c.s.values.TOKEN=nil
                   mapTransfer(c,0,902);final(c,CityTransferTypes.BY_GIFT,3);publish()
                   pool.Set(0,{[902]=4});for _=1,4 do turn(1)end
                   if (...)=='return_unproven'then
                    assert(not view(c).ratio and H.read(c).cityState=='UNKNOWN')
                    c.buildings[101]=true;assert(h.Reconcile(0,c));publish()
                   end
                   assert(T.props()[k].stage=='ACTIVE' and view(c).source==token and view(c).ratio==140)
                   -- The Store accepts a proven return without the old marker.
                   H.wonder(c,2);publish()
                   assert(H.props().records.BUILDING_WONDER_2.token==token and view(c).N==2)
                  else
                   local _,all=Players[0]:GetCities():Members();table.remove(all,1)
                   Events.CityRemovedFromMap.Fire(0,id);publish();Events.PlayerTurnActivated.Fire(7)
                   local fresh=T.fresh
                   T.fresh=function(i)local b=fresh(i);b.s.ref.x=c:GetX();b.s.ref.y=c:GetY();return b end
                   watch();local b=city(51,4);T.fresh=fresh
                   assert(T.props()[k].stage=='DESTROYED' and view(b).source~=token)
                   assert(view(b).ratio==150 and view(b).N==0 and view(b).occupied==0)
                   assert(not notices.WONDER_PRACTICE)
                  end
                  assert(h.Credit(0).E==1 and h.Credit(0).known and not crew.views['0:'..id])
                  checkHealth()
                """, path)

    def test_return_before_first_industry_entry_preserves_the_gap(self):
        runtime().execute("""
          local a=H.city(2);C.queue(a);turn(1)
          failBinding(a,1);publish();a.buildings[101]=nil
          assert(H.read(a).cityState=='UNKNOWN')
          mapTransfer(a,3,451);final(a,CityTransferTypes.BY_GIFT,0);publish()
          a.s.values.TOKEN=nil
          mapTransfer(a,0,902);final(a,CityTransferTypes.BY_GIFT,3);publish()
          assert(H.read(a).cityState=='UNKNOWN')
          H.district(a,'DISTRICT_INDUSTRIAL_ZONE',true);publish()
          assert(H.read(a).cityState=='UNKNOWN' and H.read(a).N==0)
          a.buildings[101]=true;assert(h.Reconcile(0,a));publish()
          assert(H.read(a).N==1 and H.read(a).cityState=='RECONCILED')
          assert(h.Credit(0).E==1 and not H.props().records.BUILDING_WONDER_1.token)
          checkHealth()
        """)

    def test_notification_failure_before_or_after_submission_no_replay(self):
        for fault, observer in product(('before', 'after', 'twice'), ('absent', 'enabled', 'throw')):
            with self.subTest(fault=fault, observer=observer):
                runtime(observer=observer).execute("""
                  local fault,observer=...
                  local emit=shared.FactChanges.Emit;local attempts=0
                  shared.FactChanges.Emit=function(e)
                   if e.topic=='WONDER_CREDIT'then
                    attempts=attempts+1
                    if fault=='twice' or attempts==1 then
                     if fault=='after'then emit(e)end
                     error('TEST_SEND_'..attempts,0)
                    end
                   end
                   return emit(e)
                  end
                  local writes=h.writes
                  H.wonder(c,1);publish();local revision=H.props().revision
                  H.wonder(c,1);publish();turn(1)
                  assert(attempts==1 and h.writes==writes+1 and h.Credit(0).E==1)
                  assert(study.views[key(c)].E==(fault=='after' and 1 or 0))
                  H.wonder(c,2);publish() -- same era still wakes the owner's study
                  assert(attempts==2 and h.writes==writes+2 and h.Credit(0).known and h.Credit(0).E==1)
                  assert(study.views[key(c)].E==(fault=='twice' and 0 or 1) and view(c).N==2)
                  local first=assert(h.firstFailure,'missing publication failure')
                  assert(first.stage=='WONDER_CREDIT' and first.detail=='TEST_SEND_1' and first.revision==revision)
                  assert(first.reason=='IH_NOTIFICATION_UNCONFIRMED')
                  assert(first.owner==0 and first.city==c:GetID() and first.building==101 and logged('TEST_SEND_1'))
                  assert(not h.error and h.ready and (observations==0)==(observer=='absent'))
                  assert(not logged('OPTIONAL_THROW'))
                  if fault=='twice'then assert(logged('TEST_SEND_2'))end
                  checkHealth()
                """, fault, observer)

    def test_practice_publication_is_independent_of_write_and_credit(self):
        runtime(observer='throw').execute("""
          local calls=0;local emit=shared.FactChanges.Emit
          shared.FactChanges.Emit=function(e)
           if e.topic=='WONDER_PRACTICE'then calls=calls+1;error('TEST_SEND_PRACTICE',0)end
           return emit(e)
          end
          local writes=h.writes;c.buildings[101]=true
          assert(h.Reconcile(0,c));publish()
          local first=assert(h.firstFailure)
          assert(first.stage=='WONDER_PRACTICE' and first.city==c:GetID() and logged('TEST_SEND_PRACTICE'))
          assert(h.ready and not h.error and h.Credit(0).known and h.Credit(0).E==0 and H.read(c).N==1)
          assert(not h.Reconcile(0,c));publish()
          assert(view(c).N==0 and calls==1 and h.writes==writes+1)
          H.wonder(c,3);publish()
          assert(view(c).N==2 and study.views[key(c)].E==1 and calls==1)
          checkHealth()
        """)

    def test_completed_study_and_same_turn_changes_survive_a_local_gap(self):
        runtime().execute("""
          H.wonder(c,1);publish()
          local q=c:GetBuildQueue();q.target='PROJECT_SPC_ENGINEERING_STUDY'
          Events.CityProductionChanged.Fire(0,c:GetID())
          study.Request(0,{CityID=c:GetID(),StartTurn=T.now()})
          assert(T.record(c).engineering.pending)
          Events.PlayerTurnDeactivated.Fire(0);turn(1)
          assert(T.record(c).engineering.L==1 and not c.buildings[206])
          watch()
          failBinding(c,2);H.wonder(c,3);publish()
          assert(H.read(c).N==2 and not view(c).ratio and study.views[key(c)].E==2 and c.buildings[206])
          assert(notices.WONDER_CREDIT==2 and credits==1)
          shared.Standardization.Refresh(0,c:GetID());publish()
          assert(view(c).ratio==130 and T.record(c).engineering.L==1 and notices.WONDER_PRACTICE==1)
          assert(credits==1 and study.views[key(c)].L==1 and study.views[key(c)].E==2)
          checkHealth()
        """)


if __name__ == '__main__':
    unittest.main()
