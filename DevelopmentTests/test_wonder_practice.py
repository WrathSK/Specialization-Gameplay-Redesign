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
function watchScans()
 local scans=0;local read=P.HasBuilding
 P.HasBuilding=function(b,id)
  if id>=101 and id<=106 then scans=scans+1 end
  return read(b,id)
 end
 return function()return scans end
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
                      local before=SPCCityIdentityRead.Copy(H.props())
                      local writes=h.writes
                      watch()
                      local i=initial+1
                      if fault=='none'then H.wonder(c,i)else failBinding(c,i,fault)end
                      H.wonder(c,i);publish()
                      local receipt=H.props().records['BUILDING_WONDER_'..i]
                      if fault=='none'then
                       assert(notices.WONDER_CREDIT==1 and credits==1 and not notices.WONDER_PRACTICE)
                       assert(h.Credit(0).known and h.Credit(0).E==(initial==0 and 1 or 2))
                       assert(study.views[key(c)].E==h.Credit(0).E and c.buildings[206])
                       assert(receipt.token==T.record(c).base.token and not h.firstFailure and not h.NeedsReconcile(c))
                       assert(view(c).N==i and view(c).ratio==new and H.read(c).cityState=='RECONCILED')
                       assert(C.reserve(c,1,old).error=='CREW_PROJECT_NOT_CURRENT_PRICE')
                       C.begin(c,1,new);assert(order(c).stage=='QUEUED' and order(c).price==260*new/100)
                      else
                       before.coverage='UNAVAILABLE'
                       assert(not receipt and not h.ready and h.coverageHeld and h.writes==writes)
                       assert(T.encode(before)==T.encode(H.props()),'only coverage may change')
                       assert(not notices.WONDER_CREDIT and not notices.WONDER_PRACTICE and credits==0)
                       assert(not pcall(h.Credit,0) and not pcall(H.read,c))
                       assert(C.reserve(c,1,old).error=='CREW_N_UNKNOWN','old price admitted')
                       assert(C.reserve(c,1,new).error=='CREW_N_UNKNOWN','unproved price admitted')
                       assert(not c:GetProperty(SPCCrewModel.ORDER_PROPERTY))
                       assert(not view(c).ratio and view(c).priceError=='CREW_N_UNKNOWN')
                       local cause=fault=='marker' and 'PROGRESSION_BINDING_UNAVAILABLE' or 'TEST_BIND_'..i
                       local first=h.firstFailure
                       assert(first.stage=='BIND' and first.detail:find(cause,1,true) and logged(cause))
                       assert(first.owner==0 and first.city==c:GetID() and first.building==100+i)
                       assert(first.reason=='IH_CITY_BINDING_FAILED' and first.revision==before.revision)
                       shared.Standardization.Refresh(0,c:GetID());publish()
                       assert(T.encode(before)==T.encode(H.props()) and not h.NeedsReconcile(c))
                       assert(not notices.WONDER_PRACTICE and credits==0)
                      end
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

    def test_paid_resume_keeps_its_price_across_completion_and_hold(self):
        for fault in (True, False):
            with self.subTest(fault=fault):
                runtime().execute("""
                  local fault=...
                  local p=C.begin(c,1,150);local q=c:GetBuildQueue()
                  q.progressByProject[p]=50;q.items={};crew.Refresh(0,c:GetID())
                  local serial=order(c).serial
                  ExposedMembers.SPC_P0=shared
                  local native=ExposedMembers.SPC_CrewNativeRead
                  local ui=SPCCrewProjectUI.New(P)
                  ExposedMembers.SPC_CrewNativeRead=native
                  if fault then failBinding(c,1)else H.wonder(c,1)end
                  publish()
                  local data={City=c,ProjectItems={{Type=p,Name='Old'},{Type=SPCCrewModel.Project(2,150),Name='New'}}}
                  ui.Items(data)
                  assert(#data.ProjectItems==1 and data.ProjectItems[1].SPC_CrewRetained and not data.ProjectItems[1].Disabled)
                  assert(view(c).paused==1 and view(c).occupied==1 and view(c).startable[p])
                  if fault then
                   assert(C.reserve(c,2,150).error=='CREW_N_UNKNOWN')
                   assert(crew.Describe(0,c):find('奇观',1,true))
                  end
                  C.begin(c,1,150);assert(order(c).stage=='QUEUED' and order(c).serial==serial)
                  shared.Standardization.Refresh(0,c:GetID());publish()
                  assert(order(c).price==390 and q.progressByProject[p]==50)
                  C.complete(c,p);assert(C.calls==1 and C.count(c)==1)
                  if fault then
                   assert(not view(c).ratio and C.reserve(c,1,140).error=='CREW_N_UNKNOWN')
                  else
                   assert(view(c).ratio==140)
                   C.begin(c,1,140);assert(order(c).price==364 and order(c).serial~=serial)
                  end
                  checkHealth()
                """, fault)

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

    def test_reentrant_binding_failure_identifies_the_queued_completion(self):
        for observer in ('absent', 'enabled', 'throw'):
            with self.subTest(observer=observer):
                runtime(observer=observer).execute("""
                  local other=city(2,4)
                  local store=shared.CityProgressionStore
                  local save,reference=Game.SetProperty,store.HistoricalReference
                  Game.SetProperty=function(o,k,v)
                   local result=save(o,k,v)
                   if k==SPCIndustryHistory.KEY then
                    Game.SetProperty=save
                    H.wonder(other,3);H.wonder(c,4)
                   end
                   return result
                  end
                  store.HistoricalReference=function(a)
                   if a==other then error('TEST_QUEUED_BIND',0)end
                   return reference(a)
                  end
                  watch();H.wonder(c,1)
                  store.HistoricalReference=reference
                  publish()
                  local first=h.firstFailure
                  assert(first.stage=='BIND' and first.city==other:GetID() and first.building==103)
                  assert(first.detail=='TEST_QUEUED_BIND' and logged('TEST_QUEUED_BIND'))
                  assert(not logged('OPTIONAL_THROW') and (observations==0)==((...)=='absent'))
                  assert(not h.ready and H.props().coverage=='UNAVAILABLE')
                  assert(H.props().records.BUILDING_WONDER_1.token==view(c).source)
                  assert(not H.props().records.BUILDING_WONDER_3 and not H.props().records.BUILDING_WONDER_4)
                  assert(notices.WONDER_CREDIT==1 and not notices.WONDER_PRACTICE)
                  local value=T.encode(H.props())
                  H.wonder(other,3);H.wonder(c,4);publish()
                  assert(T.encode(H.props())==value and notices.WONDER_CREDIT==1)
                  checkHealth()
                """, observer)

    def test_held_history_blocks_fresh_iv_only_and_does_not_poll(self):
        runtime().execute("""
          local other=city(2,4);local third=city(3,3)
          local scans=watchScans()
          watch()
          failBinding(c,1);publish()
          assert(not h.ready and not h.NeedsReconcile(c) and not h.NeedsReconcile(other))
          assert(not view(c).ratio and C.reserve(other,1,150).error=='CREW_N_UNKNOWN')
          assert(not c:GetProperty(SPCCrewModel.ORDER_PROPERTY) and not other:GetProperty(SPCCrewModel.ORDER_PROPERTY))
          C.begin(third,1,150);assert(order(third).price==390)
          local before=T.encode(H.props())
          for _=1,4 do turn(1);publish()end
          assert(scans()==0 and not notices.WONDER_PRACTICE and not notices.WONDER_CREDIT)
          assert(T.encode(H.props())==before and h.firstFailure.detail=='TEST_BIND_1')
          checkHealth()
        """)

    def test_read_failures_keep_the_cause_and_do_not_request_work(self):
        for operation in ('report', 'view', 'reserve'):
            with self.subTest(operation=operation):
                runtime().execute("""
                  local op=...
                  H.wonder(c,1);publish();watch()
                  local before=T.encode(H.props())
                  local scans=watchScans()
                  local store=shared.CityProgressionStore
                  local ref=store.HistoricalReference
                  store.HistoricalReference=function()error('TEST_PRACTICE_READ',0)end
                  if op=='report'then
                   local ok,why=pcall(H.read,c)
                   assert(not ok and why=='TEST_PRACTICE_READ')
                   assert(h.Describe(0,c):find('城市身份读取失败',1,true))
                   assert(h.firstFailure.stage=='READ' and h.firstFailure.detail=='TEST_PRACTICE_READ')
                  elseif op=='view'then
                   crew.Refresh(0,c:GetID())
                   assert(crew.errors[key(c)]=='CREW_READ_UNAVAILABLE')
                  else
                   assert(C.reserve(c,1,140).error=='CREW_READ_UNAVAILABLE')
                   assert(not c:GetProperty(SPCCrewModel.ORDER_PROPERTY))
                  end
                  store.HistoricalReference=ref
                  assert(logged('TEST_PRACTICE_READ') and h.ready and not h.NeedsReconcile(c))
                  assert(h.Credit(0).known and h.Credit(0).E==1)
                  for _=1,4 do turn(1);publish()end
                  assert(scans()==0 and not notices.WONDER_PRACTICE and not notices.WONDER_CREDIT)
                  crew.Refresh(0,c:GetID())
                  assert(view(c).N==1 and view(c).ratio==140 and not h.NeedsReconcile(c))
                  assert(not h.Reconcile(0,c));publish()
                  assert(T.encode(H.props())==before and not notices.WONDER_PRACTICE and credits==0)
                  checkHealth()
                """, operation)

    def test_failed_entry_check_does_not_authorize_a_wonder_scan(self):
        for fault in ('stamp', 'stamp_and_templates', 'scan'):
            with self.subTest(fault=fault):
                runtime().execute("""
                  local fault=...
                  local store=shared.CityProgressionStore
                  local stamp,templates=store.IndustryHistoryStamp,store.ReadTemplates
                  local calls=0;local scans=watchScans()
                  local before=T.encode(H.props())
                  watch()
                  if fault=='stamp_and_templates'then
                   store.ReadTemplates=function()error('TEMPLATES_TEST_ORIGINAL',0)end
                  end
                  store.IndustryHistoryStamp=function(a)
                   calls=calls+1
                   if fault~='scan' and calls==1 then error('TEST_ENTRY_STAMP',0)end
                   local value=stamp(a)
                   if fault=='scan'then value.ownerChanges=value.ownerChanges+1 end
                   return value
                  end
                  local read=P.HasBuilding
                  if fault=='scan'then
                   P.HasBuilding=function(b,id)
                    if id>=101 and id<=106 then error('TEST_UNION_READ',0)end
                    return read(b,id)
                   end
                  end
                  shared.Standardization.Refresh(0,c:GetID())
                  P.HasBuilding=read;store.IndustryHistoryStamp=stamp;store.ReadTemplates=templates
                  if fault=='scan'then
                   assert(logged('TEST_UNION_READ') and h.NeedsReconcile(c))
                   assert(shared.Standardization.warnings[key(c)]=='IH_RECONCILIATION_UNAVAILABLE')
                  else
                   assert(calls==1 and scans()==0 and logged('TEST_ENTRY_STAMP'))
                   assert(not h.NeedsReconcile(c))
                   if fault=='stamp_and_templates'then
                    assert(logged('TEMPLATES_TEST_ORIGINAL') and shared.Standardization.errors[key(c)]=='TEMPLATES_TEST_ORIGINAL')
                   end
                  end
                  shared.Standardization.Refresh(0,c:GetID());publish()
                  assert(scans()==(fault=='scan' and 6 or 0))
                  assert(h.ready and not h.NeedsReconcile(c) and T.encode(H.props())==before)
                  assert(not notices.WONDER_PRACTICE and not notices.WONDER_CREDIT)
                  checkHealth()
                """, fault)

    def test_quote_reuses_order_identity_and_reservation_reads_current_history(self):
        runtime().execute("""
          local store=shared.CityProgressionStore
          local ref,practice=store.HistoricalReference,h.Practice
          local reads,prices=0,0
          local current
          store.HistoricalReference=function(a)
           reads=reads+1;current=ref(a);return current
          end
          h.Practice=function(a)
           assert(a==current,'quote did not use the current order identity')
           prices=prices+1;return practice(a)
          end
          local scans=watchScans()
          watch()
          crew.Refresh(0,c:GetID())
          assert(reads==1 and prices==1 and view(c).ratio==150 and not crew.errors[key(c)])
          H.wonder(c,1)
          -- The old display has not been refreshed. The reservation reads the committed fact.
          assert(view(c).ratio==150)
          assert(C.reserve(c,1,150).error=='CREW_PROJECT_NOT_CURRENT_PRICE')
          assert(not c:GetProperty(SPCCrewModel.ORDER_PROPERTY))
          assert(view(c).ratio==140 and prices==3 and reads==4)
          publish();C.begin(c,1,140)
          assert(order(c).price==364 and not h.NeedsReconcile(c))
          assert(scans()==0 and not notices.WONDER_PRACTICE and notices.WONDER_CREDIT==1)
          checkHealth()
        """)

    def test_fresh_vm_preserves_receipts_and_never_reconstructs_credit(self):
        modes = ('bound', 'missed', 'missed_first', 'missing_token')
        for mode, observer in product(modes, ('absent', 'throw')):
            with self.subTest(mode=mode, observer=observer):
                warm = runtime(observer=observer)
                saved = warm.execute("""
                  local mode=...
                  if mode~='missed_first'then H.wonder(c,1);publish()end
                  if mode=='missed' or mode=='missed_first'then failBinding(c,3);publish()end
                  if mode=='missing_token'then H.props().records.BUILDING_WONDER_1.token=nil end
                  return {props=T.props(),s=c.s,buildings=c.buildings}
                """, mode)
                cold = runtime(observer=observer)
                cold.execute("""
                  local saved,mode=...
                  for k,v in pairs(saved.props)do T.propsSet(k,v)end
                  c.s=saved.s;c.buildings=saved.buildings
                  local before=T.encode(H.props())
                  H.reload();install()
                  if mode=='missing_token'then
                   assert(not h.ready and h.error=='IH_TOKEN_INVALID' and h.firstFailure.stage=='INITIALIZE')
                   assert(logged('IH_TOKEN_INVALID') and not h.coverageHeld)
                   assert(C.reserve(c,1,140).error=='CREW_N_UNKNOWN' and not pcall(h.Credit,0))
                   H.wonder(c,1);publish()
                   assert(T.encode(H.props())==before,'invalid receipt was rewritten')
                  else
                   local prior=mode~='missed_first'
                   local receipt=H.props().records.BUILDING_WONDER_1
                   if prior then assert(receipt.token==view(c).source)else assert(not receipt)end
                   assert(h.Credit(0).E==(prior and 1 or 0) and not H.props().records.BUILDING_WONDER_3)
                   if mode~='bound'then
                    assert(H.props().coverage=='UNAVAILABLE' and not h.Credit(0).known)
                    assert(H.read(c).N==(prior and 2 or 1) and H.read(c).cityState=='RECONCILED')
                    -- Study keeps an existing marker on unknown E, but cannot start a new round.
                    assert((c.buildings[206]==true)==prior and study.views[key(c)].reason=='EST_E_UNKNOWN')
                    c:GetBuildQueue().target='PROJECT_SPC_ENGINEERING_STUDY'
                    Events.CityProductionChanged.Fire(0,c:GetID())
                    study.Request(0,{CityID=c:GetID(),StartTurn=T.now()})
                    assert(not T.record(c).engineering and study.views[key(c)].reason=='EST_ENTRY_UNKNOWN')
                   else
                    assert(h.Credit(0).known and c.buildings[206] and view(c).N==1 and view(c).ratio==140)
                    assert(T.encode(H.props())==before)
                   end
                   local snapshot=T.encode(H.props())
                   if prior then H.wonder(c,1)end
                   publish()
                   assert(T.encode(H.props())==snapshot and not h.NeedsReconcile(c))
                  end
                  checkHealth()
                """, lua_value(cold, plain(saved)), mode)

    def test_transfer_and_destruction_use_permanent_identity(self):
        for path in ('transfer', 'removed_building', 'foreign_completion', 'destroy'):
            with self.subTest(path=path):
                runtime().execute("""
                  local path=...
                  local k=T.key(c);local id=c:GetID();local token=view(c).source
                  if path~='foreign_completion'then H.wonder(c,1);publish()end
                  if path~='destroy'then
                   if path=='removed_building'then c.buildings[101]=nil end
                   mapTransfer(c,3,451);final(c,CityTransferTypes.BY_GIFT,0);publish()
                   assert(T.props()[k].stage=='HELD_TRANSFER')
                   watch()
                   if path=='foreign_completion'then H.wonder(c,1);publish()end
                   c.s.values.TOKEN=nil
                   mapTransfer(c,0,902);final(c,CityTransferTypes.BY_GIFT,3)
                   assert(h.NeedsReconcile(c));publish()
                   pool.Set(0,{[902]=4});for _=1,4 do turn(1)end
                   assert(T.props()[k].stage=='ACTIVE' and view(c).source==token and view(c).ratio==140)
                   assert(not h.NeedsReconcile(c) and not notices.WONDER_CREDIT)
                   if path=='foreign_completion'then
                    assert(notices.WONDER_PRACTICE==1 and h.Credit(0).E==0 and not next(H.props().records))
                   else
                    assert(not notices.WONDER_PRACTICE and H.props().records.BUILDING_WONDER_1.token==token)
                   end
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

    def test_return_before_first_industry_entry_preserves_bound_history(self):
        runtime().execute("""
          local a=H.city(2);C.queue(a);turn(1)
          H.wonder(a,1);publish();a.buildings[101]=nil
          local token=H.props().records.BUILDING_WONDER_1.token
          assert(token==T.record(a).base.token and H.read(a).N==1)
          mapTransfer(a,3,451);final(a,CityTransferTypes.BY_GIFT,0);publish()
          a.s.values.TOKEN=nil
          mapTransfer(a,0,902);final(a,CityTransferTypes.BY_GIFT,3);publish()
          assert(H.read(a).N==1)
          watch()
          H.district(a,'DISTRICT_INDUSTRIAL_ZONE',true);publish()
          assert(H.read(a).N==1 and H.read(a).cityState=='RECONCILED')
          assert(h.Credit(0).E==1 and H.props().records.BUILDING_WONDER_1.token==token)
          assert(not notices.WONDER_PRACTICE and not notices.WONDER_CREDIT)
          checkHealth()
        """)

    def test_claim_establishes_local_practice_once_even_when_empty(self):
        for present in (True, False):
            with self.subTest(present=present):
                runtime().execute("""
                  local store=shared.CityProgressionStore
                  local present=...
                  local b=H.city(2,true);C.queue(b)
                  local district=H.district(b,'DISTRICT_INDUSTRIAL_ZONE',true)
                  watch()
                  if present then H.wonder(b,1)end
                  T.take(b)
                  local state=store.ClaimState(0,b)
                  assert(state.eligible and state.set.INDUSTRY and H.read(b).cityState=='UNKNOWN')
                  store.ClaimComplete(0,b,{reference=state.reference,token=state.token,kind='INDUSTRY',
                   project='PROJECT_SPC_CLAIM_INDUSTRY',turn=Game.GetCurrentGameTurn(),
                   districtID=district:GetID(),type='DISTRICT_INDUSTRIAL_ZONE'})
                  local info=P.Info
                  P.Info=function(t,k)
                   if t=='Projects' and k==900 then return {ProjectType='PROJECT_SPC_CLAIM_INDUSTRY'}end
                   return info(t,k)
                  end
                  Events.CityProjectCompleted.Fire(0,b:GetID(),900);publish()
                  local report=H.read(b)
                  assert(report.cityState=='RECONCILED' and report.N==(present and 1 or 0) and report.E==0)
                  assert(notices.WONDER_PRACTICE==1 and not notices.WONDER_CREDIT and credits==0)
                  assert(not h.NeedsReconcile(b) and not h.Reconcile(0,b));publish()
                  for j=1,3 do T.invest(b,35020+j)end
                  pool.Set(0,{[b:GetID()]=4});for _=1,4 do turn(1)end
                  assert(view(b).ratio==(present and 140 or 150) and notices.WONDER_PRACTICE==1)
                  assert(not next(H.props().records) and h.Credit(0).E==0)
                  checkHealth()
                """, present)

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

    def test_completed_study_survives_same_turn_changes_or_a_missed_completion(self):
        for fault in (True, False):
            with self.subTest(fault=fault):
                runtime().execute("""
                  H.wonder(c,1);publish()
                  local q=c:GetBuildQueue();q.target='PROJECT_SPC_ENGINEERING_STUDY'
                  Events.CityProductionChanged.Fire(0,c:GetID())
                  study.Request(0,{CityID=c:GetID(),StartTurn=T.now()})
                  assert(T.record(c).engineering.pending)
                  Events.PlayerTurnDeactivated.Fire(0);turn(1)
                  assert(T.record(c).engineering.L==1 and not c.buildings[206])
                  watch()
                  if (...)then failBinding(c,2)else H.wonder(c,2)end
                  H.wonder(c,3);publish()
                  assert(T.record(c).engineering.L==1 and not notices.WONDER_PRACTICE)
                  if (...)then
                   assert(not h.ready and not view(c).ratio and not c.buildings[206])
                   assert(not notices.WONDER_CREDIT and credits==0)
                   assert(not H.props().records.BUILDING_WONDER_2 and not H.props().records.BUILDING_WONDER_3)
                  else
                   assert(H.read(c).N==3 and view(c).ratio==130 and c.buildings[206])
                   assert(notices.WONDER_CREDIT==2 and credits==1)
                   assert(study.views[key(c)].L==1 and study.views[key(c)].E==2)
                  end
                  checkHealth()
                """, fault)


if __name__ == '__main__':
    unittest.main()
