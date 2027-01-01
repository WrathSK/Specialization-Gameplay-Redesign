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
from test_environment_assembly import prepare_hd_inputs, replay
from test_pu11_package_absence import NATIVE, mirror_bridge, scalars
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
    'report': "SPCExpeditionTrainingDiagnostics.Report=function()attempts=attempts+1;error('REPORT_FAILED')end",
    'sender': '''SPCExpeditionTrainingDiagnostics.RouteSender=function()
                  return function()attempts=attempts+1;error('RESULT_FAILED')end end''',
    'event': """local create=SPCExpeditionTrainingDiagnostics.New
      SPCExpeditionTrainingDiagnostics.New=function(...)
       local a=create(...)
       a.Event=function(_,_,state)
        attempts=attempts+1
        if state then state.phase='BAD';state.trainingToken='BAD' end
        error('INJECTED_EVENT',0)
       end
       a.Unit=function(_,_,row)
        attempts=attempts+1;row.phase='BAD';error('INJECTED_UNIT',0)
       end
       a.Load=function()attempts=attempts+1;error('INJECTED_LOAD',0)end
       return a
      end""",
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
        if not db.execute("SELECT 1 FROM Buildings WHERE BuildingType GLOB 'BUILDING_SPC_MEANING_CITY_*'").fetchone():
            replay(db, hd=True, selected={'SPC_MeaningYields'})
        return game_rows(db, (*TABLES, 'SPC_DevelopmentEffects', 'Building_GreatWorks'))


# Dedicated registration modules can be left out of the test package as well.
OBSERVERS = ('ReadinessSummary','CarrierHealthTrace','CapitalInvestmentDiagnostics','EventTimingDiagnostics')


def package(mode, *, omit=()):
    if mode not in ABSENT:
        return PackageVFS()
    xml = ET.parse(ROOT/'Mod/SpecializationP0.modinfo')
    for parent in ('./Files', './InGameActions/ImportFiles'):
        part = xml.find(parent)
        for name in (LOGGER,*omit):
            entry, = [e for e in part.findall('File') if e.text == name+'.lua']
            part.remove(entry)
    with patch('pathlib.Path.read_bytes', return_value=ET.tostring(xml.getroot())):
        stripped = PackageVFS(missing_include=mode, forbidden_globals=['SPC'+n for n in (LOGGER,*omit)])
    assert not {n+'.lua' for n in (LOGGER,*omit)} & (stripped.files | stripped.imports)
    return stripped


def fault_loader(vm, mode, load):
    vm.execute('attempts=0')
    def include(name):
        result = load(name)
        if name == LOGGER and mode in FAULTS:
            vm.execute(FAULTS[mode])
        return result
    vm.globals().include = include


def gameplay(mode, *, omit=()):
    ctx = Context(name='Gameplay', vfs=package(mode,omit=omit))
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

    def test_standardization_report_prices_only_matching_buildings(self):
        from test_refactor_s4b import standard
        vm = standard(ready=False)
        vm.execute("""
          Locale={Lookup=function(name)return name end}
          local rows,build=P.Rows,SPCStandardizationCatalog.Build
          P.Rows=function(name)
            local result=rows(name)
            if name=='SPC_StandardizationTargets' then
              table.insert(result,{Kind='DISTRICT',TargetType='DISTRICT_CAMPUS',CarrierType='CAMPUS_10'})
            elseif name=='SPC_StandardizationLevels' then
              for level=1,2 do table.insert(result,{Kind='DISTRICT',TargetType='DISTRICT_CAMPUS',
                CarrierType='CAMPUS_'..(10+2*level),Level=level})end
            end
            return result
          end
          for _,n in ipairs({10,12,14})do
            local name='CAMPUS_'..n
            info[name]={Index=name,BuildingType=name,InternalOnly=1,PrereqDistrict='DISTRICT_CITY_CENTER',CitizenSlots=0,Housing=0}
          end
          SPCStandardizationCatalog.Build=function(p)
            local cat=build(p)
            cat.districts.DISTRICT_CAMPUS={base='DISTRICT_CAMPUS',name='Campus'}
            return cat
          end
          -- Both sources know the Granary. Only city 5 knows the Campus.
          knowledge[5].districts.learned.DISTRICT_CAMPUS={observedType='DISTRICT_CAMPUS'}
          send('0,5,0,2,10;0,3,0,2,11;0,1,0,2,12',3)
          fire('LoadScreenClose')
        """)
        report = vm.eval('std.Describe(0,cities[1])')
        self.assertIn('区域：Campus 建造 +14%', report.splitlines())
        self.assertIn('建筑：Granary 建造 +14% / 购买折扣 4%', report.splitlines())
        self.assertIn('金币或信仰值购买折扣，购买条件不变', report)
        self.assertNotIn('区域逐模板购买折扣', report)
        vm.execute('cities[5].active=3;std.SourceChanged(0,5)')
        lines = vm.eval('std.Describe(0,cities[1])').splitlines()
        self.assertIn('区域：Campus 建造 +10%', lines)
        self.assertIn('建筑：Granary 建造 +12% / 购买折扣 2%', lines)

    def test_study_report_limits_purchase_discounts_without_a_listener(self):
        vm = service('throw')
        vm.execute(study.STUDY)
        vm.execute("c=S.make();S.begin(c);S.endturn();S.begin(c);S.endturn()")
        report = vm.eval('study.Describe(0,c)')
        self.assertIn('建造 +4 个百分点，建筑购买折扣 4%', report)
        self.assertIn('区域只享受建造加成', report)
        self.assertIn('金币或信仰值购买折扣，购买条件不变', report)
        self.assertNotIn('未接入', report)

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

    def test_queued_network_receipt_requires_the_actual_route_fingerprint(self):
        # S5C2 used a current fingerprint with two reversed routes. Exercise
        # that mismatch separately from the actual current success contract.
        for mode in ('enabled','disabled',*ABSENT,'sender'):
            for case in ('current','mismatch','error'):
                with self.subTest(mode=mode,case=case),legacy_source_observation():
                    vm=commerce_fixture(mode)
                    vm.globals().include('NetworkSender')
                    vm.globals().inject=case
                    if mode not in ABSENT:
                        vm.execute("""
                          onResult=SPCExpeditionTrainingDiagnostics.RouteSender(function(result,failed)
                           status=result;failedTurn=failed
                          end)
                        """)
                    vm.execute("""
                      local b=net.players[0];local before=b.seq;local accepted=b.acceptedSeq
                      ExposedMembers.SPC_P0={Version=P.VERSION,NetworkBridge=net,RouteSignalRevision=shared.RouteSignalRevision}
                      PlayerOperations={EXECUTE_SCRIPT=1}
                      local sends=0
                      UI={RequestPlayerOperation=function(pid,_,p)
                       sends=sends+1
                       if inject=='error' then error('NETWORK_SEND_UNCERTAIN',0)end
                       net.Receive(pid,p)
                      end}
                      Game.GetLocalPlayer=function()return 0 end
                      local public={status='COMPLETE_UI_SHADOW',snapshot={count=3,turn=turn,signal=shared.RouteSignalRevision,
                       fingerprint=b.fingerprint,keys={'a','b','c'},routes={
                       a={originPlayer=0,originCityID=4,destinationPlayer=0,destinationCityID=2,traderUnitID=10},
                       b={originPlayer=0,originCityID=1,destinationPlayer=0,destinationCityID=2,traderUnitID=11},
                       c={originPlayer=0,originCityID=5,destinationPlayer=0,destinationCityID=2,traderUnitID=12}}}}
                      if inject=='mismatch' then
                       local wire=public.snapshot.routes
                       wire.b.originCityID=2;wire.b.destinationCityID=1;wire.c.originCityID=2;wire.c.destinationCityID=5
                      end
                      b.revalidation='NEEDS_REVALIDATION';b.refreshing=true
                      local pulse=SPCNetworkSender.New(P,onResult)
                      pulse(public);pulse(public)
                      assert(b.seq==before and sends==1)
                      if inject~='error' then assert(ExposedMembers.SPC_NetworkRequestInFlight)end
                      b.refreshing=false;net.FlushPending()
                      for i=1,100 do pulse(public)end
                      assert(not ExposedMembers.SPC_NetworkRequestInFlight and sends==1)
                      local b=net.players[0]
                      if inject~='error' then assert(b.acceptedSeq>accepted)end
                      if inject=='current' then assert(not counts.send_timeout and b.fingerprint==public.snapshot.fingerprint)
                      else assert(counts.send_timeout==1)end
                      local f=public.lastDeliveryFailure
                      if inject=='current' then
                       assert(f==nil and net.TransactionCurrent(0))
                      else
                       assert(f and f.owner==0 and f.turn==turn and f.seq==before+1 and f.epoch==net.epoch)
                       if inject=='mismatch' then
                        assert(b.fingerprint~=public.snapshot.fingerprint and f.reason=='NETWORK_ACK_FINGERPRINT_MISMATCH')
                       else
                        assert(f.reason=='NETWORK_SEND_ERROR' and f.errorCode=='NETWORK_SEND_UNCERTAIN')
                       end
                      end
                    """)
                    if mode=='enabled':
                        self.assertEqual(vm.eval('status'),'DUPLICATE' if case=='current' else 'FAILED_TURN')
                    if mode=='sender':
                        self.assertGreater(vm.eval('attempts'),0)


EXPEDITION_PROFILES = (*PROFILES,'event')


def expedition(mode, *, returned=False):
    """Real Store/Gate/Training and production queue. Missing profiles get no listener binding."""
    import test_expedition_returned_source as restored
    import test_expedition_training_source_loss as source

    with (legacy_source_observation(), patch.object(store,'LuaRuntime',TrackedLua51),
          patch.object(store,'instrument_store',lambda text:text)):
        vm = store.fixture()
        native = vm.globals().include
        def resolve(name):
            if name==LOGGER and mode in ABSENT:
                raise AssertionError('SERVICE_REQUESTED_OBSERVER')
            return native(name)
        fault_loader(vm,mode,resolve)
        if mode not in ABSENT:
            vm.execute("""
              function bindListeners(P,out)
               include('SafeCallbacks')
               include('ExpeditionTrainingDiagnostics')
               local observer=SPCExpeditionTrainingDiagnostics
               observer.BindGameplay(P,out)
               pcall(function()out.Production=observer.Production(P)end)
              end
            """)
        vm.execute(source.SETUP)
        if returned:
            vm.execute(restored.PEACE.replace("T.start()\n",""))
            vm.execute(restored.RETURN)
        return vm


def ui_context(name,mode,setup=NATIVE, *, omit=()):
    ctx=Context(name=name,vfs=package(mode,omit=omit))
    include=ctx.globals().include
    ctx.execute('print=function()end')
    ctx.execute(setup)
    fault_loader(ctx,mode,include)
    ctx.load(name)
    return ctx


def expedition_ui(name,mode):
    """Use an existing native/HD fixture. Execute the actual packaged entry and shared include."""
    import test_expedition_gate as native_gate
    import test_expedition_spy_gate as gate
    import test_expedition_spy_activity_ui as activity
    import test_expedition_training_ui as training

    entry='UI/'+name
    source=(ROOT/'Mod'/(entry+'.lua')).read_text()
    ctx=Context(name=entry,vfs=package(mode))
    ctx.execute("print=function()end")
    if name=='ExpeditionSpyActivity':
        # The Python refresh fixture uses Lua 5.2+ tuple packing in its simulated native dispatcher.
        ctx.execute("table.pack=function(...)return {n=select('#',...),...}end;table.unpack=unpack")

    class Fixture(TrackedLua51):
        def __init__(self,*args,**kwargs):
            self._lua=ctx.lua
            ctx.load('IdentityEqual',included=True)
        def execute(self,code,*args,**kwargs):
            if code!=source:
                return super().execute(code,*args,**kwargs)
            # The older fixtures supply other modules and native UI functions.
            # Only the observer lookup uses the package's missing-file behavior.
            native=self.globals().include
            def resolve(symbol):
                if symbol==LOGGER:
                    return ctx.load(symbol,included=True)
                return native(symbol)
            fault_loader(ctx,mode,resolve)
            return ctx.load(entry)

    factories={'CrewProjectOrder':training.production_adapter,
               'ExpeditionTrainingName':training.naming,
               'ExpeditionSpyWindow':lambda:gate.gate(window=True),
               'ExpeditionSpyActivity':activity.bridge}
    with (legacy_source_observation(),patch.object(native_gate,'LuaRuntime',Fixture),
          patch.object(activity,'LuaRuntime',Fixture)):
        vm=factories[name]()
    assert vm._lua is ctx.lua and any(r['module']==entry+'.lua' and not r['included'] for r in ctx.loads)
    assert any(r['module']==LOGGER+'.lua' and r['included'] for r in ctx.loads)
    return ctx


def city_presentation(mode):
    import test_culture_institutions as institutions
    from test_b265_city_presentation import presentation
    ctx=Context(name='UI/CityPotential',vfs=package(mode))
    def load(vm):
        assert vm is ctx.lua
        # The legacy control fixture sets its own player identity and a counting observer.
        # Remove the latter before exercising real includes, including the missing profiles.
        ctx.execute('SPCExpeditionTrainingDiagnostics=nil;print=function()end')
        def resolve(name):
            if name!='RuntimeCore':
                return ctx.load('UI/'+name if name=='LevelBannerModel' else name,included=True)
        fault_loader(ctx,mode,resolve)
        ctx.load('UI/CityPotential')
    with patch.object(institutions,'LuaRuntime',lambda:ctx.lua):
        presentation(load=load)
    return ctx


class ExpeditionIsolation(unittest.TestCase):
    def test_real_startup_delivery_and_shutdown_without_shared_observation(self):
        # Remove both manifest records and prohibit pre-injected replacements.
        # Run the full package first, then delete other optional registration modules too.
        expected=None
        for mode,omit in [(m,()) for m in (*PROFILES,'sender')]+[(m,OBSERVERS) for m in ABSENT]:
            with self.subTest(mode=mode,omit=omit):
                g=gameplay(mode,omit=omit)
                states={k:v.state for k,v in g.eval('services.StartStatus').items()}
                self.assertEqual(63,len(states))
                self.assertEqual({'OK'},set(states.values()))
                self.assertNotIn('CarrierHealthTrace',states)
                self.assertTrue({'ExpeditionSpyGate','ExpeditionTraining','NetworkBridge'}<=states.keys())
                if expected is None:
                    expected=states
                self.assertEqual(expected,states)
                g.execute('Events.LoadScreenClose.Fire();publish();assert(services.NetworkBridge.ready)')
                u=ui_context('UI/BackgroundRoutes',mode,omit=omit)
                mirror_bridge(g,u)
                packets=[]
                def request(pid,op,p):
                    assert pid==0 and op==1
                    packets.append(scalars(p))
                u.globals().UI.RequestPlayerOperation=request
                u.execute('turn=...;init()',g.eval('turn'))
                self.assertEqual(['NETWORK_PUSH'],[p['Action'] for p in packets])
                g.execute("""
                   GameEvents.SPC_P0_Request.Fire(0,...);publish()
                   local n=services.NetworkBridge
                   assert(n.TransactionCurrent(0) and n.players[0].acceptedSeq==n.players[0].seq)
                """,g.table(packets[0]))
                mirror_bridge(g,u)
                u.execute('for i=1,100 do publish()end;assert(not ExposedMembers.SPC_NetworkRequestInFlight)')
                if mode=='enabled':
                    u.execute("assert(ExposedMembers.SPC_P0_BackgroundRoutes.senderResult=='DUPLICATE')")
                if mode in (*ABSENT,'disabled'):
                    u.execute('assert(ExposedMembers.SPC_P0_BackgroundRoutes.senderResult==nil)')
                    g.execute('assert(ExposedMembers.SPC_B205TrainingTrace==nil)')
                if mode in ABSENT:
                    for ctx in (g,u):
                        self.assertIsNone(ctx.globals()['SPC'+LOGGER])
                        self.assertGreater(ctx.load_counts['missing'],0)
                        self.assertNotIn(LOGGER+'.lua',ctx.vfs.files|ctx.vfs.imports)
                        for module in omit:
                            self.assertIsNone(ctx.globals()['SPC'+module])
                u.execute('shutdown();publish();assert(ExposedMembers.SPC_P0_BackgroundRoutes==nil)')
                self.assertEqual(1,len(packets))
                if mode=='sender':
                    self.assertGreater(u.globals().attempts,0)

    def test_training_receipts_replay_and_cold_read_have_one_saved_result(self):
        expected=None
        for mode in EXPEDITION_PROFILES:
            for order in ('complete();born()', 'born();complete()'):
                with self.subTest(mode=mode,order=order),legacy_source_observation():
                    vm=expedition(mode)
                    vm.execute("""
                      reserveHome()
                      local function verify(...)
                       assert(select('#',...)==1)
                       local result=...
                       assert(result.owner==0 and result.city==home:GetID() and result.count==1)
                       for key in pairs(result)do assert(key=='owner' or key=='city' or key=='turn' or key=='count')end
                      end
                      verify(ExposedMembers.SPC_ExpeditionQueueRead(0,home:GetID(),{}))
                      local view=capacity.CurrentTraining(0)
                      assert(view.sourceCity==home:GetID() and view.trainingQueued)
                      view.trainingToken='CORRUPT'
                      assert(capacity.CurrentTraining(0).trainingToken=='reserve_A')
                      function born()Events.UnitAddedToMap.Fire(0,71)end
                      function complete()Events.CityProductionCompleted.Fire(0,home:GetID(),0,90,false)end
                      home.trainingCount=0;entity(71)
                    """)
                    if mode=='enabled':
                        self.assertIn('reader=PRODUCTION_UI:',trace_line(vm,'QUEUE_SAMPLE'))
                    vm.execute(order)
                    vm.execute("""
                      Events.GameCoreEventPublishComplete.Fire()
                      assert(not capacity.CurrentTraining(0) and not home.buildings[777])
                      assert(capacity.Read(0).phase=='NAMING' and capacity.Read(0).unitID==71)
                      complete();born();Events.GameCoreEventPublishComplete.Fire()
                      assert(teamWrites==5)
                      cold()
                      local s=capacity.Read(0)
                      assert(teamWrites==5 and s.phase=='NAMING' and s.unitID==71 and s.trainingToken=='reserve_A')
                      checkOther(false,'occupied')
                    """)
                    saved=plain(vm.eval('T.props().SPC_EXPEDITION_TEAM_P0'))
                    if expected is None:
                        expected=saved
                    self.assertEqual(expected,saved)
                    if mode in ABSENT:
                        vm.execute('assert(not bindListeners and not SPCExpeditionTrainingDiagnostics)')
                    if mode in ('record','factory','event'):
                        self.assertGreater(vm.globals().attempts,0)

    def test_sync_reason_remains_local_with_no_logger_and_next_city_can_train(self):
        for mode in EXPEDITION_PROFILES:
            with self.subTest(mode=mode):
                vm=expedition(mode,returned=True)
                vm.execute("""
                  home.s.values.TOKEN='FOREIGN_TOKEN'
                  assert(not request(home,'SYNC','conflict').eligible)
                  local e=shared.ExpeditionTraining.lastSyncFailure
                  assert(e and e.owner==0 and e.city==902 and e.reason=='PROGRESSION_BINDING_CONFLICT')
                  assert(e.detail:find(e.reason,1,true) and not capacity.Read(0).blocked and teamWrites==0)
                  checkOther(true,'clean');assert(request(other,'RESERVE','next').reserved)
                  assert(teamWrites==1 and other.buildings[777] and capacity.Read(0).sourceCity==other:GetID())
                """)
                if mode=='enabled':
                    self.assertIn('FACTS_READ_FAILED',vm.eval("""(function()
                      for _,e in ipairs(ExposedMembers.SPC_B205TrainingTrace.entries)do
                       if e.stage=='TRAINING_SYNC_FACTS' and e.requestKey=='conflict' then
                        assert(e.readErrorCode=='PROGRESSION_BINDING_CONFLICT');return e.line
                       end
                      end
                    end)()"""))

    def test_transfer_waits_for_positive_off_map_evidence_and_releases_once(self):
        for mode in EXPEDITION_PROFILES:
            with self.subTest(mode=mode),legacy_source_observation():
                vm=expedition(mode)
                vm.execute("""
                  reserveHome();offMap=1;lose();Events.GameCoreEventPublishComplete.Fire()
                  assert(offReads==1 and capacity.Read(0).stop==capacity.TransferredOrder)
                  for i=1,50 do Events.PlayerTurnActivated.Fire(0);Events.GameCoreEventPublishComplete.Fire()end
                  checkOther(false,'waiting');assert(offReads==1)
                  cold();assert(offReads==2 and capacity.Read(0).phase=='HELD')
                  local info=P.Info
                  P.Info=function(t,k)if t=='Units' and k==91 then return GameInfo.Units[91]end;return info(t,k)end
                  entity(72,91);offMap=0;Events.UnitAddedToMap.Fire(0,72)
                  Events.GameCoreEventPublishComplete.Fire()
                  assert(offReads==3 and capacity.Read(0).phase=='ENDED');checkOther(true,'freed')
                  local writes=teamWrites
                  Events.UnitAddedToMap.Fire(0,72);Events.GameCoreEventPublishComplete.Fire()
                  assert(teamWrites==writes and offReads==3)
                  assert(request(other,'RESERVE','next').reserved and other.buildings[777])
                """)

    def test_production_panel_submits_one_training_order_and_detaches(self):
        for mode in EXPEDITION_PROFILES:
            with self.subTest(mode=mode):
                c=expedition_ui('CrewProjectOrder',mode)
                c.execute("""
                  accessReads=0
                  GameInfo.Units.UNIT_SPC_RESTRUCTURING_TEAM={Index=4,Hash=999}
                  GameInfo.Buildings={BUILDING_SPC_RESTRUCTURING_ACCESS={Index=66}}
                  function city:GetBuildings()
                   return {HasBuilding=function(_,index)if index==66 then accessReads=accessReads+1 end;return false end}
                  end
                  CityCommandResults={FAILURE_REASONS=22};MilitaryFormationTypes={STANDARD_MILITARY_FORMATION=0}
                  local data=GetDataHelper();GetDataHelper()
                  assert(#data.UnitItems==1 and data.UnitItems[1].Type==kind)
                  BuildUnit(city,data.UnitItems[1])
                  hooks.GameCoreEventPublishComplete()
                  assert(nativeBuilds==1)
                  -- Model the chosen unit appearing on the native queue after BuildUnit returns.
                  entries={{Directive=1,UnitType=100}}
                  for i=1,20 do hooks.GameCoreEventPublishComplete()end
                  assert(state().trainingQueued and nativeBuilds==1)
                  local actions={};for _,p in ipairs(sentPackets)do actions[#actions+1]=p.Action end
                  assert(table.concat(actions,',')=='SYNC,RESERVE,CONFIRM,SYNC')
                  assert(ExposedMembers.SPC_ExpeditionQueueRead and ExposedMembers.SPC_ExpeditionOffMapCount)
                  panelShutdown()
                  assert(not ExposedMembers.SPC_ExpeditionQueueRead and not ExposedMembers.SPC_ExpeditionOffMapCount)
                """)
                if mode in (*ABSENT,'disabled','factory'):
                    self.assertEqual(0,c.eval('accessReads'))
                if mode=='enabled':
                    self.assertEqual(1,c.eval('accessReads'))
                    for stage in ('UI_ROW','REST_TRAINING_LIST','UI_BUILD_RETURNED'):
                        self.assertIn('stage='+stage,trace_line(c,stage))
                if mode in ('factory','record','event'):
                    self.assertGreater(c.eval('attempts'),0)

    def test_naming_releases_observers_and_submits_exact_team_once(self):
        for mode in EXPEDITION_PROFILES:
            with self.subTest(mode=mode):
                c=expedition_ui('ExpeditionTrainingName',mode)
                c.execute("""
                  mirror();hooks.LoadScreenClose();hooks.GameCoreEventPublishComplete()
                  advanceName(.25);advanceName(.25)
                  assert(calls==1 and lastName.UnitID==50 and lastName.NameOffmapChecked)
                  shutdown()
                  assert(not nameTurn and not nameSelection and not ExposedMembers.SPC_ExpeditionTrainingNameStatus)
                """)
                if mode in (*ABSENT,'disabled'):
                    self.assertIsNone(c.eval('ExposedMembers.SPC_B205TrainingTrace'))
                if mode in ('event','record','factory'):
                    self.assertGreater(c.eval('attempts'),0)

    def test_spy_travel_survives_missing_trace_failed_unit_sample_and_failed_report(self):
        for mode in (*EXPEDITION_PROFILES,'report'):
            with self.subTest(mode=mode):
                c=expedition_ui('ExpeditionSpyWindow',mode)
                c.execute("""
                  formTeam('diagnostics');assert(initCalls==0 and nameConfirmCalls==1)
                  selectedID=40;UI.GetHeadSelectedUnit=function()return units[selectedID]end
                  gateOpen()
                  Controls.TravelButton.click();assert(Controls.Report.text:find('GAIN_BLOCKED'))
                  Controls.CloseButton.click();gateOpen('TRAVEL',40)
                  instanceManagers.SPCExpeditionDestination.instances[1].DestinationButton.click()
                  Controls.NormalConfirmButton.click();assert(nativeCalls==1 and placeCalls==0)
                  units[40].x=15;units[40].y=8;currentTurn=85;ownTurn(2)
                  Controls.CloseButton.click();gateOpen()
                  Controls.RefreshButton.click();assert(Controls.Report.text:find('PHASE_ARRIVED'))
                  assert(not Controls.EndButton and destroys==0 and nativeCalls==1)
                  shutdown();assert(not mission and not publish and not gateOpen and not turnBegin)
                """)
                if mode in ('event','factory','report'):
                    self.assertGreater(c.eval('attempts'),0)

    def test_activity_control_keeps_exact_sleep_and_release(self):
        for mode in EXPEDITION_PROFILES:
            with self.subTest(mode=mode):
                c=expedition_ui('ExpeditionSpyActivity',mode)
                c.execute("""
                  publish('SLEEP');assert(sleepCalls==1 and #packets==1 and packets[1].Result=='ASLEEP')
                  for i=1,100 do Events.GameCoreEventPublishComplete()end
                  publish('RELEASE',true)
                  assert(wakeCalls==1 and #packets==2 and packets[2].Result=='RELEASED')
                  assert(units[42].activity==0 and update==nil)
                  shutdown();assert(update==nil)
                """)
                if mode in ('event','factory','record'):
                    self.assertGreater(c.eval('attempts'),0)

    def test_city_send_and_layout_causes_survive_next_change_and_listener_failure(self):
        for mode in PROFILES:
            with self.subTest(mode=mode):
                c=city_presentation(mode)
                c.execute("""
                  assert(#requests==1 and Controls.ActiveIcon.icon=='ICON_SPC_LEVEL_CULTURE_3')
                  throwing=true;LuaEvents.SPC_ManagementCapacityChanged();Events.GameCoreEventPublishComplete()
                  local e=ExposedMembers.SPC_CityPresentationFailure
                  assert(e and e.owner==0 and e.city==4 and e.phase=='READ_REQUEST')
                  assert(e.reason=='PRESENTATION_SEND_FAILED' and e.token==requests[2].Token)
                  for i=1,100 do Events.GameCoreEventPublishComplete()end
                  assert(#requests==2)
                  throwing=false;nativeActive=4;LuaEvents.SPC_ManagementCapacityChanged();Events.GameCoreEventPublishComplete()
                  assert(#requests==3 and rows.items[4].State.text=='当前')
                  local original=Controls.ActiveIcon.SetIcon
                  Controls.ActiveIcon.SetIcon=function()error('/path/CityPotential.lua:187: PRESENTATION_TEST_FAILED',0)end
                  nativeActive=3;LuaEvents.SPC_ManagementCapacityChanged();Events.GameCoreEventPublishComplete()
                  local f=ExposedMembers.SPC_CityPresentationFailure
                  assert(f.reason=='PRESENTATION_CALLBACK_FAILED' and f.errorCode=='PRESENTATION_TEST_FAILED',tostring(f.reason)..' '..tostring(f.errorCode))
                  assert(f.owner==0 and f.city==4 and f.errorLine==187 and f.errorFile=='CityPotential.lua')
                  Controls.ActiveIcon.SetIcon=original
                  nativeActive=2;LuaEvents.SPC_ManagementCapacityChanged();Events.GameCoreEventPublishComplete()
                  assert(#requests==5 and Controls.ActiveIcon.icon=='ICON_SPC_LEVEL_CULTURE_2')
                  stopBridge();assert(actionParent.destroyed==Controls.ActiveShortcut and not ExposedMembers.SPC_CityPresentationFailure)
                """)

    def test_capacity_timeout_keeps_the_draft_and_never_resends_automatically(self):
        from test_management_capacity_preview import MODEL,CapacityPreview
        for mode in PROFILES:
            with self.subTest(mode=mode):
                hud=ui_context('UI/ManagementCapacityPreview',mode,MODEL)
                check=CapacityPreview('test_placement_and_repeat_load_then_shutdown')
                check.lua=hud.lua
                check.test_placement_and_repeat_load_then_shutdown()
                c=ui_context('UI/ManagementCapacityPreview',mode,MODEL)
                c.execute("""
                  Events.LoadGameViewStateDone.fire();Controls.OpenButton.click();reply(true,sampleView())
                  rows[4].Plus.click()
                  local send=UI.RequestPlayerOperation
                  UI.RequestPlayerOperation=function(...)send(...);error('CAPACITY_NO_ACK',0)end
                  Controls.Confirm.click()
                  local f=ExposedMembers.SPC_CapacityUIFailure
                  assert(f.owner==0 and f.token==packets[2].Token and f.reason=='CAPACITY_NO_ACK')
                  assert(f.action=='CAPACITY_SET' and f.outcome=='UNCONFIRMED')
                  assert(not ContextPtr.update and not Controls.Confirm.disabled and changed==0)
                  for i=1,100 do Events.GameCoreEventPublishComplete.fire()end
                  assert(#packets==2 and changed==0)
                  UI.RequestPlayerOperation=send
                  Controls.Confirm.click();ContextPtr.update(11)
                  f=ExposedMembers.SPC_CapacityUIFailure
                  assert(f.phase=='CAPACITY_UI_TIMEOUT' and f.token==packets[3].Token and f.outcome=='UNCONFIRMED')
                  assert(not ContextPtr.update and #packets==3 and changed==0)
                  Controls.Confirm.click();reply(true,sampleView(1))
                  assert(changed==1 and #packets==4)
                  ContextPtr.stop();assert(not ExposedMembers.SPC_CapacityUIFailure)
                """)
                if mode in ('record','factory'):
                    self.assertGreater(c.eval('attempts'),0)

    def test_population_observer_cannot_load_the_gate_or_add_idle_scans(self):
        for mode in EXPEDITION_PROFILES:
            with self.subTest(mode=mode):
                vm=expedition(mode)
                vm.execute("""
                  local read=Game.GetProperty;local reads=0
                  Game.GetProperty=function(self,key)
                   if key=='SPC_EXPEDITION_TEAM_P0' then reads=reads+1 end
                   return read(self,key)
                  end
                  local pop=GameEvents.OnCityPopulationChanged
                  pop.Fire(0,home:GetID(),1);Events.CityPopulationChanged.Fire(0,home:GetID(),17)
                  Events.PlayerTurnDeactivated.Fire(0)
                  assert(reads==0 and teamWrites==0 and capacity.CurrentTraining(0)==nil)
                  reserveHome();local writes=teamWrites;local before=reads
                  samples=0;home.GetPopulation=function()samples=samples+1;return 21 end
                  for i=1,5 do pop.Fire(0,home:GetID(),1)end
                  Events.PlayerTurnDeactivated.Fire(0)
                  assert(reads==before and teamWrites==writes and capacity.CurrentTraining(0).trainingQueued)
                """)
                active=mode in ('enabled','event')
                for event in ('Events.CityPopulationChanged','GameEvents.OnCityPopulationChanged',
                              'Events.PlayerTurnDeactivated'):
                    self.assertEqual(int(active),vm.eval('#'+event+'.list'))
                if mode=='enabled':
                    self.assertIn('popEvents=5',trace_line(vm,'POP_SUMMARY'))
                    self.assertEqual(5,vm.eval('samples'))  # first, second, fourth, summary, turn end
                else:
                    self.assertEqual(0,vm.eval('samples'))
