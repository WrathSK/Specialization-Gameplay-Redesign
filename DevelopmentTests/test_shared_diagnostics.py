"""D2. Use the real Gameplay entry and isolated Lua 5.1 service fixtures.

The database supplies catalogue rows only. Native objects, event order, storage
and loader failures are simulated. No user-game or native include claims.
"""
from contextlib import closing
from functools import lru_cache
import sqlite3
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET
import zlib

from project_paths import external_database
from refactor_harness import Context, PackageVFS, ROOT, TrackedLua51, legacy_source_observation, measure
from test_b244_capital_storage import plain
from test_effective_building_tiers import game_rows, lua_value, TABLES
from test_environment_assembly import prepare_hd_inputs
from test_pu11_package_absence import NATIVE
import test_b235_engineering as study
import test_b236_crews as crew
import test_b247_restructuring as restructuring
import test_industry_history as history
import test_store_write_boundaries as store


LOGGER = 'ExpeditionTrainingDiagnostics'
ABSENT = ('throw', 'silent_nil')
INDUSTRY = ('IndustryHistory', 'IndustrySupport', 'IndustrySupportBind', 'Standardization',
            'StandardizationEffects', 'EngineeringStudyProjects', 'CrewProjects',
            'CrewProjectsBind', 'IndustryWonderEffects', 'Restructuring')
PROFILES = ('enabled', 'disabled', *ABSENT, 'factory', 'record')
FAULTS = {
    'disabled': 'SPCExpeditionTrainingDiagnostics.ENABLED=false',
    'formatter': "SPCExpeditionTrainingDiagnostics.Failure=function()attempts=attempts+1;error('FORMAT_FAILED')end",
    'factory': """SPCExpeditionTrainingDiagnostics.New=function()
        attempts=attempts+1;error('INJECTED_FACTORY',0)end""",
    'record': """SPCExpeditionTrainingDiagnostics.New=function(_,role)
        return {Record=function(stage,row)
          attempts=attempts+1
          if row then row.phase='BAD';row.reason='BAD';row.owner=-1 end
          error('INJECTED_RECORD',0)
        end}
      end""",
}


@lru_cache(maxsize=1)
def catalogue():
    # Use the project's explicit read-only HD input, never the live Mods tree.
    path = external_database(ROOT)
    with (closing(sqlite3.connect(path.as_uri()+'?mode=ro&immutable=1', uri=True)) as src,
          closing(sqlite3.connect(':memory:')) as db):
        src.backup(db)
        db.create_function('Make_Hash', 1, lambda value: zlib.crc32(value.encode()))
        prepare_hd_inputs(db)
        return game_rows(db, (*TABLES, 'SPC_DevelopmentEffects'))


def package(mode):
    if mode not in ABSENT:
        return PackageVFS()
    xml = ET.parse(ROOT/'Mod/SpecializationP0.modinfo')
    for parent in ('./Files', './InGameActions/ImportFiles'):
        part = xml.find(parent)
        entry, = [e for e in part.findall('File') if e.text == LOGGER+'.lua']
        part.remove(entry)
    with patch('pathlib.Path.read_bytes', return_value=ET.tostring(xml.getroot())):
        stripped = PackageVFS(missing_include=mode, forbidden_globals=['SPC'+LOGGER])
    assert LOGGER+'.lua' not in stripped.files | stripped.imports
    return stripped


def fault_loader(vm, mode, load):
    vm.execute('attempts=0')
    def include(name):
        result = load(name)
        if name == LOGGER and mode in FAULTS:
            vm.execute(FAULTS[mode])
        return result
    vm.globals().include = include


def gameplay(mode):
    ctx = Context(name='Gameplay', vfs=package(mode))
    ctx.globals().tables = lua_value(ctx.lua, catalogue())
    ctx.execute(NATIVE + """
      Map={GetGridSize=function()return 32,24 end}
      GameConfiguration.GetStartTurn=Game.GetCurrentGameTurn
      function Game:GetProperty(k)return properties[k]end
      function Game:SetProperty(k,v)properties[k]=v end
      local ids={Buildings='BuildingType',Districts='DistrictType',DistrictReplaces='CivUniqueDistrictType',
                 SPC_DevelopmentEffects='DistrictType'}
      for name,rows in pairs(tables)do
       local index={}
       for _,r in ipairs(rows)do
        if name=='Buildings' then r.InternalOnly=r.InternalOnly==1;r.IsWonder=r.IsWonder==1 end
        if ids[name] and r[ids[name]] then index[r[ids[name]]]=r end
        index[r.Index]=r
       end
       GameInfo[name]=setmetatable(index,{__call=function()
        local i=0;return function()i=i+1;return rows[i]end
       end})
      end
      tables=nil
    """)
    fault_loader(ctx, mode, ctx.globals().include)
    ctx.load('Gameplay')
    ctx.execute('services=ExposedMembers.SPC_P0')
    return ctx


def service(mode='enabled', *, rest=False, single=None):
    """Independent of Gameplay. Remove the observer AND registration when absent."""
    with (legacy_source_observation(), patch.object(store, 'LuaRuntime', TrackedLua51),
          patch.object(store, 'instrument_store', lambda text: text)):
        vm = store.fixture()
        files = package(mode)
        original = vm.globals().include
        def resolve(name):
            if mode in ABSENT and files.reason(name+'.lua',True) and name == LOGGER:
                if mode=='silent_nil':
                    return None
                raise FileNotFoundError('PACKAGE_NOT_PACKAGED:'+name)
            return original(name)
        fault_loader(vm, mode, resolve)
        vm.execute('out={};faults=0')
        load = vm.globals().include
        if mode not in ABSENT:
            load('SafeCallbacks')
            load(LOGGER)
            if single:
                vm.execute("""
                  local stage=...
                  local open=SPCExpeditionTrainingDiagnostics.New
                  SPCExpeditionTrainingDiagnostics.New=function(P,role)
                   local listener=open(P,role)
                   local record=listener.Record
                   listener.Record=function(name,row)
                    if name==stage and faults==0 then
                     faults=faults+1;error('INJECTED_RECORD',0)
                    end
                    record(name,row)
                   end
                   return listener
                  end
                """,single)
        if rest:
            load('Restructuring')
            vm.execute(restructuring.SETUP)
        else:
            for name in ('StandardizationCatalog','Standardization','IndustryHistory','EngineeringStudyProjects','CrewProjects'):
                load(name)
            vm.execute(history.SETUP)
        if mode not in ABSENT:
            vm.execute("""
              function bind(P,listeners)
               SPCExpeditionTrainingDiagnostics.BindGameplay(P,listeners)
               out=listeners
              end
            """)
        else:
            assert vm.globals().SPCExpeditionTrainingDiagnostics is None
        if rest:
            if mode not in ABSENT:
                vm.execute('bind(P,out)')
            vm.execute('Z.service(out.Restructuring)')
        else:
            vm.execute('H.start(bind)')
        return vm


def credit_setup(vm):
    vm.execute("""
      c=H.city(1);T.governor(nil)
      function checkHistory()
       local h=H.props()
       local credit=shared.IndustryHistory.Credit(0)
       assert(credit.known and credit.E==2 and h.coverage=='COMPLETE' and h.revision==3)
       assert(h.records.BUILDING_WONDER_1 and h.records.BUILDING_WONDER_3)
      end
    """)


class IndustryIsolation(unittest.TestCase):
    def test_gameplay_starts_history_projects_and_restructuring(self):
        for mode in PROFILES:
            with self.subTest(mode=mode):
                ctx = gameplay(mode)
                states = ctx.eval('services.StartStatus')
                for name in INDUSTRY:
                    self.assertEqual(states[name].state, 'OK', (name,states[name].code))
                ctx.execute("""
                  Events.LoadScreenClose.Fire();publish()
                  Events.PlayerTurnActivated.Fire(0);publish()
                  assert(services.IndustryHistory.Credit(0).known and services.Restructuring.ready)
                """)
                if mode in ('record','factory'):
                    self.assertGreater(ctx.globals().attempts,0)

    def test_wonder_receipts_and_fresh_vm_agree_in_all_profiles(self):
        expected = None
        for mode in PROFILES:
            with self.subTest(mode=mode):
                vm = service(mode)
                credit_setup(vm)
                vm.execute("""
                  H.wonder(c,1);H.wonder(c,1);H.wonder(c,3);checkHistory()
                  assert(H.historyWrites==3)
                """)
                receipt = plain(vm.eval('H.props()'))
                if mode=='enabled':
                    expected = receipt
                else:
                    self.assertEqual(receipt,expected)
                cold = service(mode)
                cold.globals().saved = lua_value(cold,receipt)
                cold.execute('T.propsSet(SPCIndustryHistory.KEY,saved);H.reload()')
                credit_setup(cold)
                cold.execute('checkHistory()')
                self.assertEqual(plain(cold.eval('H.props()')),receipt)
                if mode in ('record','factory'):
                    self.assertGreater(vm.globals().attempts,0)

    def test_one_observer_exception_cannot_downgrade_coverage(self):
        for event in ('INDUSTRY_HISTORY_INITIALIZED','INDUSTRY_WONDER_RECORDED',
                      'INDUSTRY_WONDER_DUPLICATE','INDUSTRY_HISTORY_RESTORED'):
            with self.subTest(event=event):
                vm = service(single=event)
                credit_setup(vm)
                vm.execute("""
                  H.wonder(c,1);H.wonder(c,1);H.wonder(c,3);H.reload()
                  assert(faults==1)
                  checkHistory();assert(H.historyWrites==3)
                """)

    def test_real_ledger_failure_still_protects_the_missing_completion(self):
        for mode in ('enabled','throw','record'):
            with self.subTest(mode=mode):
                vm = service(mode)
                credit_setup(vm)
                vm.execute("""
                  local set=Game.SetProperty
                  local skipped=false
                  Game.SetProperty=function(o,k,value)
                   if k==SPCIndustryHistory.KEY and not skipped then skipped=true;return end
                   return set(o,k,value)
                  end
                  H.wonder(c,1)
                  local h=shared.IndustryHistory
                  assert(skipped and not h.ready and h.error=='IH_WRITE_UNCONFIRMED' and h.coverageHeld)
                  local first=h.firstFailure
                  assert(first.reason=='IH_WRITE_UNCONFIRMED' and first.stage=='COMPLETION')
                  assert(first.owner==0 and first.city==c:GetID() and first.building==101)
                  assert(H.props().coverage=='UNAVAILABLE' and not next(H.props().records))
                  H.reload()
                  assert(not shared.IndustryHistory.Credit(0).known)
                """)

    def test_second_queued_completion_owns_its_failure(self):
        vm = service('throw')
        credit_setup(vm)
        vm.execute("""
          local second=H.city(2)
          local set=Game.SetProperty
          local count=0
          Game.SetProperty=function(o,k,value)
           if k==SPCIndustryHistory.KEY then
            count=count+1
            if count==1 then H.wonder(second,3)elseif count==2 then return end
           end
           return set(o,k,value)
          end
          H.wonder(c,1)
          local h=shared.IndustryHistory
          assert(h.coverageHeld and h.firstFailure.reason=='IH_WRITE_UNCONFIRMED')
          assert(h.firstFailure.city==second:GetID() and h.firstFailure.building==103)
          assert(H.props().records.BUILDING_WONDER_1 and not H.props().records.BUILDING_WONDER_3)
        """)

    def test_control_two_confirmed_wonder_receipts(self):
        vm = service()
        credit_setup(vm)
        vm.execute('H.wonder(c,1);H.wonder(c,3);checkHistory()')

    def test_crew_confirmation_grants_once_with_or_without_observation(self):
        reference = None
        for mode in PROFILES:
            with self.subTest(mode=mode):
                vm = service(mode)
                vm.execute(crew.SETUP.replace('SPCCrewProjects.Start(P,shared)',
                                               'SPCCrewProjects.Start(P,shared,nil,out.CrewProjects)'))
                vm.execute("""
                  c=C.make();local project=C.begin(c);C.complete(c,project)
                  Events.GameCoreEventPublishComplete.Fire()
                  assert(C.calls==1 and C.count(c)==1 and not crew.busy)
                  C.reload(c);Events.GameCoreEventPublishComplete.Fire()
                  assert(C.calls==1 and C.count(c)==1 and not crew.busy)
                """)
                result = plain(vm.eval('{C.props,C.calls,T.props(),H.props()}'))
                if mode=='enabled':
                    reference = result
                else:
                    self.assertEqual(result,reference)

    def test_restructuring_configuration_and_consumption_are_independent(self):
        reference = None
        for mode in PROFILES:
            with self.subTest(mode=mode):
                vm = service(mode,rest=True)
                vm.execute("""
                  assert(Z.run().ok and c.markers.BUILDING_SPC_REALLOCATING and Z.kills==0)
                  T.turn(5);u.x=second:GetX()
                  assert(Z.run().ok and Z.kills==1)
                  Events.LoadScreenClose.Fire();Events.GameCoreEventPublishComplete.Fire()
                  assert(T.control(c).specialization=='CULTURE' and T.control(c).potential==3)
                  assert(Z.kills==1 and not c.markers.BUILDING_SPC_REALLOCATING)
                """)
                if mode=='enabled':
                    line = trace_line(vm,'REST_CONFIGURED')
                    for item in ('phase=SETTLED','teamKey=TEAM:400','mode=CULTURE','taskDue=5'):
                        self.assertIn(item,line)
                result = plain(vm.eval('{Z.kills,T.props(),svc.ready,svc.errors}'))
                if mode=='enabled':
                    reference = result
                else:
                    self.assertEqual(result,reference)

    def test_study_receipts_and_templates_survive_a_failing_recorder(self):
        reference = None
        for mode in PROFILES:
            with self.subTest(mode=mode):
                vm = service(mode)
                vm.execute(study.STUDY.replace('SPCEngineeringStudyProjects.Start(P,shared)',
                                               'SPCEngineeringStudyProjects.Start(P,shared,out.EngineeringStudyProjects)'))
                vm.execute("""
                  c=S.make();S.begin(c);S.endturn();S.begin(c);S.endturn()
                  assert(S.finishes(c)==2 and S.L(c)==2 and H.ledger(c).learned.BUILDING_A)
                  Events.CityProjectCompleted.Fire(0,c:GetID(),9001)
                  Events.GameCoreEventPublishComplete.Fire()
                  assert(S.finishes(c)==2 and S.L(c)==2 and not S.state(c).value.pending)
                """)
                result = plain(vm.eval('{T.props(),H.props(),H.ledger(c),S.state(c).value}'))
                if mode=='enabled':
                    reference = result
                    self.assertIn('count=2', trace_line(vm,'ENGINEERING_STUDY'))
                    self.assertIn('templateCount=1', trace_line(vm,'INDUSTRY_TEMPLATES_COMMITTED'))
                else:
                    self.assertEqual(result,reference)

    def test_restructuring_owns_sync_error_and_next_real_change(self):
        for mode in PROFILES:
            with self.subTest(mode=mode):
                vm = service(mode,rest=True)
                vm.execute("""
                  markerFail=true;source.markers.BUILDING_SPC_RESTRUCTURING_ACCESS=nil
                  local ok,reason=svc.Refresh(0,source:GetID())
                  assert(not ok and reason=='REST_MARKER_WRITE_UNCONFIRMED')
                  local failure=shared.ErrorLog.entries[#shared.ErrorLog.entries]
                  assert(failure.label=='Restructuring.Sync.0:'..source:GetID())
                  assert(failure.text:find(reason,1,true))
                  markerFail=false;assert(svc.Refresh(0,source:GetID()))
                  assert(source.markers.BUILDING_SPC_RESTRUCTURING_ACCESS)
                """)

    def test_standardization_records_no_optional_snapshot_without_listener(self):
        from test_refactor_s4b import standard
        outcomes = []
        for callback in (None, raising_listener):
            vm = standard(listener=callback)
            vm.execute("""
              assert(stdValue(1)==14)
              knowledge[5]=false;studies[3]=2;std.SourceChanged(0,3)
              assert(stdValue(1)==14 and std.records['0:1'].sources[5].provenance=='RETAINED')
              cities[5].active=2;std.SourceChanged(0,5);assert(stdValue(1)==14)
              cities[3].active=3;std.SourceChanged(0,3);assert(stdValue(1)==10)
            """)
            if callback:
                self.assertGreater(vm.globals().projections,0)
            else:
                vm.execute("for _,r in pairs(std.records)do assert(not r.observedValues and not r.observed)end")
            outcomes.append(vm.eval('created,removed,stdValue(1),std.changes'))
        self.assertEqual(*outcomes)

    def test_wonder_bonus_has_a_real_pending_cause_then_repairs_the_right_city(self):
        from test_refactor_s5d4c8 import fixture
        for callback in (None,raising_listener):
            vm = fixture(listener=callback)
            vm.execute("""
              assert(has(1,'ERA_ANCIENT_30') and has(2,'ERA_ANCIENT_30'))
              resetVisits();facts[1].activeStatus='UNKNOWN';loss(1);pulse()
              assert(not has(1,'ERA_ANCIENT_30') and has(2,'ERA_ANCIENT_30'))
              assert(w.errors['0:1']=='IW_ACTIVE_UNKNOWN')
              facts[1].activeStatus='KNOWN'
              emit('GameEvents.BuildingPillageStateChanged',0,1,idx('ERA_ANCIENT_30'),false)
              pulse();assert(has(1,'ERA_ANCIENT_30') and not w.errors['0:1'])
            """)
            if callback:
                self.assertGreater(vm.globals().projections,0)

    def test_industry_base_change_keeps_local_work_and_carriers(self):
        from test_refactor_s9e2b import dual
        outcomes = []
        for callback in (None,raising_listener):
            vm = dual(listener=callback)
            vm.execute("""
              assert(ind.ReadBase(0,cities[2])==6)
              local before=ind.changes
              production[12]=8;nativeEvent('ImprovementChanged',13,1,7,9);pulse(4)
              assert(ind.ReadBase(0,cities[2])==8 and ind.changes>before)
              assert(shared.ResearchCross.samples[0].rows['2:12'].yields.PRODUCTION==8)
            """)
            if callback:
                self.assertGreater(vm.globals().projections,0)
            outcomes.append(vm.eval('writes,ind.changes,productionReads,state()'))
        self.assertEqual(*outcomes)


def trace_line(vm,stage):
    return vm.eval("""function(stage)
      local rows=ExposedMembers.SPC_B205TrainingTrace.entries
      for i=#rows,1,-1 do if rows[i].stage==stage then return rows[i].line end end
      error('MISSING_TRACE:'..stage)
    end""")(stage)


def raising_listener(vm):
    vm.execute("""
      projections=0
      function failRecord(stage,row)
       projections=projections+1;row.owner=-1;row.expected=-1;error('INJECTED_RECORD',0)
      end
    """)
    return vm.globals().failRecord


def commerce_fixture(mode):
    import test_culture_network as culture
    import test_b239_commerce as commercial

    def bind(vm):
        fault_loader(vm,mode,vm.globals().include)
        culture.bind_trace(vm)

    def base():
        return culture.fixture(observers=None if mode in ABSENT else bind)

    with (legacy_source_observation(), patch.object(culture,'LuaRuntime',TrackedLua51),
          patch.object(commercial,'network_fixture',base)):
        return commercial.fixture()


def capacity_fixture(mode):
    import test_management_capacity as capacity
    ctx = Context(name='Capacity',vfs=package(mode))
    ctx.execute('ExposedMembers={};results={};print=function()end')
    ctx.execute(capacity.HARNESS)
    fault_loader(ctx,mode,ctx.globals().include)
    if mode not in ABSENT:
        ctx.load('SafeCallbacks')
        ctx.globals().include(LOGGER)
        ctx.execute('SPCExpeditionTrainingDiagnostics.BindGameplay(P,results)')
    ctx.load('ManagementCapacity')
    ctx.execute('C=SPCManagementCapacity.Start(P,shared,results.ManagementCapacity)')
    capacity.capacity_request(ctx)
    return ctx


class NetworkIsolation(unittest.TestCase):
    def test_current_receivers_get_the_same_proof_errors_and_confirmed_exit(self):
        import test_o7_network_trace as cases
        # Current receivers send their own route to the hub. Keep the B450
        # comparison's original route direction and expectations in that test.
        routes = '0,4,0,2,10;0,1,0,2,11;0,5,0,2,12'
        expected = None
        for mode in cases.MODES:
            with self.subTest(mode=mode):
                ctx = cases.network(mode)
                outcome = cases.outcomes(ctx,routes)
                if mode=='enabled':
                    expected = outcome
                    for stage in ('NETWORK_VERIFIED','NETWORK_PUBLIC','NETWORK_REPORT_ERROR',
                                  'NETWORK_WAIT','NETWORK_HEALTH','NETWORK_STATE'):
                        self.assertTrue(ctx.eval('rows')[stage],stage)
                else:
                    self.assertEqual(outcome,expected)
                if mode in ABSENT:
                    self.assertFalse(any(r['module']==LOGGER+'.lua' for r in ctx.loads))
                if mode=='record_error':
                    self.assertGreater(ctx.eval('recordAttempts'),0)
                    self.assertNotIn('CORRUPTED',ctx.eval('reportFailure'))
                ctx.execute("""
                  send('',0);settle()
                  assert(net.TransactionCurrent(0) and amount(cities[1])==0 and amount(cities[4])==2)
                  local writes=created+removed
                  settle();assert(created+removed==writes and not cn.busy)
                """)

    def test_temporary_hold_has_no_effect_write_and_fresh_negative_reduces_gold(self):
        outcomes = []
        for mode in PROFILES:
            with self.subTest(mode=mode):
                vm = commerce_fixture(mode)
                vm.execute("""
                  P.RouteUnitRelevant=function(_,id)return id==10 end
                  assert(toggle(2,'DISTRICT_CAMPUS',true))
                  local before=com.writes
                  assert(ownedGold(cities[2])==15 and net.TransactionCurrent(0))
                  Events.UnitOperationStarted.Fire(0,10)
                  net.CheckEvidence(false);com.SourceChanged(0,2)
                  assert(not net.TransactionCurrent(0) and view(2).stage=='RETAINED')
                  assert(com.writes==before and ownedGold(cities[2])==15)
                  Events.PlayerTurnDeactivated.Fire(0);GameEvents.PlayerTurnStarted.Fire(0)
                  assert(com.writes==before and ownedGold(cities[2])==15)
                  send('',0);com.SourceChanged(0,2)
                  assert(net.TransactionCurrent(0) and ownedGold(cities[2])==6 and view(2).stage=='READY')
                  send('0,4,0,2,10;0,1,0,2,11;0,5,0,2,12',3);com.SourceChanged(0,2)
                  assert(ownedGold(cities[2])==15 and commerceWrites==1)
                """)
                outcomes.append(vm.eval('com.writes,created,removed,commerceWrites,view(2).revision'))
                if mode in ABSENT:
                    self.assertIsNone(vm.globals().SPCExpeditionTrainingDiagnostics)
        self.assertEqual(len(set(outcomes)),1)

    def test_overdue_warning_survives_removal_and_resets_only_with_real_evidence(self):
        import test_network_hold_overdue as cases
        for hook in (None,raising_listener):
            with legacy_source_observation(), patch.object(cases,'LuaRuntime',TrackedLua51):
                vm = cases.runtime(observer=hook)
                cases.stuck_city(vm)
                vm.execute("""
                  turnTo(2);assert(#notes==0 and not net.OverdueText(0))
                  turnTo(3);assert(#notes==1 and net.OverdueText(0))
                  assert(notes[1].hash=='NOTIFICATION_SPC_NETWORK_HOLD_OVERDUE' and notes[1].x==4)
                  turnTo(4);assert(#notes==1)
                """)
                vm.execute(f"cities[4].fail=false;send({cases.ROUTES});assert(not net.OverdueText(0))")
                vm.execute(f"cities[4].fail=true;send({cases.ROUTES});turnTo(5);turnTo(6);assert(#notes==2)")
                if hook:
                    self.assertGreater(vm.globals().projections,0)

    def test_commercial_receipts_and_cost_only_sampler(self):
        from test_o7_commercial_trace import PROFILE,run_commercial
        reference = None
        for mode in PROFILE:
            with self.subTest(mode=mode):
                ctx = run_commercial(mode)
                outcome = tuple(ctx.eval(k) for k in ('capOutcome','devOutcome','commerceOutcome'))
                if mode=='present':
                    reference = outcome
                    self.assertGreater(ctx.eval('observerReads'),0)
                    self.assertEqual(ctx.eval('turnRows'),2)
                    self.assertIn('phase=ACTIVE',trace_line(ctx,'DEVELOPMENT_SIGNED'))
                else:
                    self.assertEqual(outcome,reference)
                    self.assertEqual(ctx.eval('turnRows'),0)
                    if mode!='record_throws':
                        self.assertEqual(ctx.eval('observerReads'),0)
                for item in ctx.loads:
                    if item['module']==LOGGER+'.lua':
                        self.assertNotIn(item['parent'],('Mod/Commerce.lua','Mod/DevelopmentInvestment.lua'))

    def test_development_write_and_debit_failure_have_independent_owner_evidence(self):
        from test_o7_commercial_trace import fixture,development
        for mode in ('present','disabled',*ABSENT,'factory_throws','record_throws'):
            with self.subTest(mode=mode):
                ctx = fixture(mode)
                development(ctx)
                ctx.execute("""
                  T.failKey(T.key(source));assert(not sign())
                  local f=dev.lastWriteFailure
                  assert(dev.lastRequest.reason=='STORE_WRITE_UNCONFIRMED')
                  assert(f.owner==0 and f.city==source:GetID() and f.phase=='DEBIT_INTENT_WRITE')
                  assert(f.readable and f.readPoint=='POSTWRITE' and f.writeStatus=='RETURNED' and not f.matches)
                  assert(not sign() and moneyCalls==0 and not dev.lastDebit)
                """)
                ctx = fixture(mode)
                development(ctx)
                ctx.execute("""
                  moneyFail='AFTER';assert(not sign() and moneyCalls==1)
                  assert(dev.lastRequest.reason=='DEVELOPMENT_MONEY_UNCONFIRMED')
                  local f=dev.lastDebit
                  assert(not f.called and f.readable and not f.accepted and f.actual<0)
                  assert(f.city==source:GetID() and f.target==research:GetID())
                  assert(math.abs(f.actual-f.requested)<1e-6)
                  dev.Reconcile(0);assert(not sign() and moneyCalls==1 and not active())
                  assert(dev.lastDebit==f)
                """)

    def test_capacity_reply_survives_failed_view_then_ticks_and_withdraws(self):
        reference = None
        for mode in PROFILES:
            with self.subTest(mode=mode):
                ctx = capacity_fixture(mode)
                ctx.execute("""
                  local read=C.View
                  C.View=function()error('CAPACITY_VIEW_BROKEN',0)end
                  request(0,{Action='CAPACITY_SET',Token='set',Allocations='1:4;2:2'})
                  local r=shared.CapacityReply
                  assert(r.ok and not r.view and r.viewReason=='CAPACITY_VIEW_BROKEN')
                  C.View=read;turn=turn+1;C.Tick(0)
                  request(0,{Action='CAPACITY_READ',Token='read'})
                  assert(shared.CapacityReply.ok and shared.CapacityReply.view.used==6)
                  cities[1].owner=62;cities[1]=nil;Events.CityRemovedFromMap.Fire(0,1)
                  assert(shared.CapacitySummary.used==2)
                  turn=turn+1;C.Tick(0)
                  assert(not props[SPCManagementCapacity.KEY..'0'].cities['1'])
                """)
                result = plain(ctx.eval('{writes,emitted,props,shared.CapacityReply,shared.CapacitySummary}'))
                if mode=='enabled':
                    reference = result
                    self.assertIn('city=1',trace_line(ctx,'CAPACITY_CITY_REMOVED'))
                else:
                    self.assertEqual(result,reference)

    def test_gameplay_presentation_failure_cannot_block_capacity_reply(self):
        for mode in (*PROFILES,'formatter'):
            with self.subTest(mode=mode):
                ctx = gameplay(mode)
                for name in ('NetworkBridge','Commerce','DevelopmentInvestment','CultureNetwork','ManagementCapacity'):
                    self.assertEqual(ctx.eval('services.StartStatus')[name].state,'OK',name)
                ctx.execute("""
                  Players[0].GetGovernors=function()return {GetGovernorPoints=function()return 11 end}end
                  Events.LoadScreenClose.Fire();publish()
                  GameEvents.SPC_P0_Request.Fire(0,{Action='CITY_PRESENTATION_READ',CityID=35,Token='d2test'});publish()
                  assert(services.CityPresentationView.error:find('PRESENTATION_CITY_UNAVAILABLE',1,true))
                  GameEvents.SPC_P0_Request.Fire(0,{Action='CAPACITY_READ',Token='d2next'});publish()
                  local reply=services.CapacityReply
                  assert(reply.ok and reply.token=='d2next' and reply.view.total==11 and reply.view.used==0)
                """)
                if mode=='enabled':
                    self.assertIn('errorCode=PRESENTATION_CITY_UNAVAILABLE',trace_line(ctx,'INSTITUTION_FACTS'))
                if mode=='formatter':
                    self.assertGreater(ctx.globals().attempts,0)
