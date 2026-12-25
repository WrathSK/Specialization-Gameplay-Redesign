"""D1. Execute actual capital code with and without the two observer files.

The package root has a deliberately empty catalogue. The populated fixture uses
the actual Store, with simulated cities, commercial facts, network and Treasury.
Missing imports and injected failures are isolation checks, not native evidence.
"""
from pathlib import Path
from unittest.mock import patch
import unittest
import xml.etree.ElementTree as ET

from refactor_harness import Context, PackageVFS, ROOT, TrackedLua51, legacy_source_observation, measure
from test_pu11_package_absence import NATIVE
from test_b241_capital import SETUP
from test_b244_capital_storage import plain, lua_value
import test_store_write_boundaries as store


DETAIL = 'CapitalInvestmentDiagnostics'
TRACE = 'ExpeditionTrainingDiagnostics'
BOTH = (DETAIL, TRACE)
PROFILES = ('enabled', 'no_detail', 'neither', 'silent', 'disabled', 'factory', 'projection', 'record')
FAULTS = {
    'disabled': 'SPCExpeditionTrainingDiagnostics.ENABLED=false',
    'factory': """SPCExpeditionTrainingDiagnostics.New=function()
        calls=calls+1;error('FACTORY_FAULT')end""",
    'projection': """SPCCapitalInvestmentDiagnostics.Readback=function()
        calls=calls+1;error('CapitalInvestmentDiagnostics.lua:71: attempt to index a nil value PRIVATE')end""",
    'record': """SPCExpeditionTrainingDiagnostics.New=function()
        return {Record=function(stage,value)
         calls=calls+1;value.errorCode='OVERRIDE';value.savedMatches=true;value.phase='FAKE'
         error(setmetatable({},{__tostring=function()error('PRIVATE')end}))
        end}
       end""",
}


def profile(absent, mode):
    return PackageVFS(absent=absent, missing_include=mode,
                      forbidden_globals=['SPC' + name for name in absent])


def capital(absent=(), mode='throw', fault=None):
    """Use real module loading, never insert substitute globals for absent files."""
    files = profile(absent, mode)
    with (legacy_source_observation(), patch.object(store, 'LuaRuntime', TrackedLua51),
          patch.object(store, 'instrument_store', lambda source: source)):
        vm = store.fixture()
        vm.execute(SETUP.rsplit('C.service()', 1)[0])
        load = vm.globals().include

        def include(name):
            path = name + '.lua'
            reason = files.reason(path, True)
            if reason == 'ABSENT' and mode == 'silent_nil':
                return None
            if reason:
                raise FileNotFoundError(f'PACKAGE_{reason}:{path}')
            return load(name)

        vm.globals().include = include
        include('CapitalInvestment')
        # The diagnostic and its registration are both omitted from a stripped
        # service. The full root below also exercises a leftover registration.
        vm.execute('calls=0;rawget=nil')
        if DETAIL not in absent:
            include(DETAIL)
            if TRACE not in absent:
                include(TRACE)
            if fault:
                vm.execute(FAULTS[fault])
            vm.execute("""
              local service=C.service
              function C.service()
               service()
               attached,attachError=pcall(SPCCapitalInvestmentDiagnostics.Start,P,cap)
              end
            """)
        vm.execute('C.service()')
        if not absent:
            assert vm.globals().attached, vm.globals().attachError
        assert vm.eval('cap.OnResult~=nil') == (not absent and fault not in ('disabled','factory'))
        for name in files.forbidden_globals:
            assert vm.globals()[name] is None, name
        return vm


def variant(name):
    if name == 'no_detail':
        return capital([DETAIL])
    if name in ('neither', 'silent'):
        return capital(BOTH, 'silent_nil' if name == 'silent' else 'throw')
    return capital(fault=None if name == 'enabled' else name)


def business(vm):
    # Compare entire published views (including revisions), requests, saved
    # history and exact receipts. No trace, log or counter can define equality.
    return plain(vm.eval("""{views=cap.views,rev=cap.revision,ack=cap.lastRequest,
      failure=cap.reconcileFailure,error=cap.error,properties=T.props(),writes=T.writes(),
      balance=balance,transfers=moneyCalls,rolls=rolls,access=source.markers}"""))


def trace(vm, stage, phase=None):
    entries = vm.eval('ExposedMembers.SPC_B205TrainingTrace.entries')
    return [plain(v) for _, v in entries.items()
            if v.stage == stage and (phase is None or v.phase == phase)]


def gameplay(absent=(), mode='throw', *, package=None):
    vm = Context(name='Gameplay', vfs=package or profile(absent, mode))
    vm.execute(NATIVE + """
      Map={GetGridSize=function()return 32,24 end}
      GameConfiguration.GetStartTurn=Game.GetCurrentGameTurn
      function Game:GetProperty(k)return properties[k]end
      function Game:SetProperty(k,v)properties[k]=v end
    """)
    vm.load('Gameplay')
    vm.execute("""
      local s=ExposedMembers.SPC_P0
      assert(s.StartStatus.CapitalInvestment.state=='OK')
      local store=s.CityProgressionStore
      local visit=store.VisitCapital
      visits=0
      store.VisitCapital=function(...)visits=visits+1;return visit(...)end
      Events.LoadScreenClose.Fire()
      assert(visits==1)
      Events.PlayerTurnActivated.Fire(0)
      publish()
      assert(visits==2 and not s.CapitalInvestment.error)
    """)
    return vm


class CapitalIsolation(unittest.TestCase):
    def test_gameplay_control_visits_store_on_load_and_next_turn(self):
        vm = gameplay()
        self.assertTrue(vm.eval("type(ExposedMembers.SPC_P0.CapitalInvestment.OnResult)=='function'"))
        self.assertEqual(len([e for e in trace(vm, 'CONTEXT_START') if e['traceRole']=='CAPITAL']), 1)

    def test_gameplay_registers_capital_without_the_detail_file(self):
        for mode in ('throw', 'silent_nil'):
            with self.subTest(mode=mode):
                vm = gameplay([DETAIL], mode)
                self.assertIsNone(vm.globals().SPCCapitalInvestmentDiagnostics)
                self.assertIsNone(vm.eval('ExposedMembers.SPC_P0.CapitalInvestment.OnResult'))

    def test_stripped_package_matches_the_production_startup(self):
        full = gameplay()
        doc = ET.parse(ROOT / 'Mod/SpecializationP0.modinfo')
        path = DETAIL + '.lua'
        for parent in ('./Files','./InGameActions/ImportFiles'):
            node, = [n for n in doc.findall(parent + '/File') if n.text == path]
            doc.find(parent).remove(node)
        # Only the disposable manifest changes. The context executes the exact
        # same Gameplay source, with no replacement globals or include stub.
        with patch.object(Path, 'read_bytes', return_value=ET.tostring(doc.getroot())):
            stripped = PackageVFS(forbidden_globals=['SPC' + DETAIL])
        self.assertNotIn(path, stripped.files | stripped.imports)
        vm = gameplay(package=stripped)
        self.assertIsNone(vm.globals().SPCCapitalInvestmentDiagnostics)
        self.assertIsNone(vm.eval('ExposedMembers.SPC_P0.CapitalInvestment.OnResult'))
        for check in ('ExposedMembers.SPC_P0.StartStatus', 'properties', 'visits'):
            self.assertEqual(plain(vm.eval(check)), plain(full.eval(check)))

    def test_service_and_store_without_either_file(self):
        for mode in ('throw', 'silent_nil'):
            with self.subTest(mode=mode):
                vm = capital(BOTH, mode)
                vm.execute("""
                  assert(C.confirm() and moneyCalls==1)
                  T.turn(10)
                  assert(C.contract().stage=='SETTLED' and moneyCalls==2)
                  cap.Reconcile(0)
                  assert(moneyCalls==2)
                """)

    def test_service_without_the_shared_trace(self):
        vm = capital([TRACE])
        vm.execute("assert(C.confirm() and moneyCalls==1)")
        source = (ROOT / 'Mod/CapitalInvestment.lua').read_text()
        for dependency in BOTH:
            self.assertNotIn(dependency, source)

    def test_visit_failure_does_not_latch_reconciliation(self):
        for missing in (False, True):
            with self.subTest(missing=missing):
                vm = capital([DETAIL] if missing else [], 'silent_nil')
                vm.execute("""
                  if SPCCapitalInvestmentDiagnostics then
                   SPCCapitalInvestmentDiagnostics.Error=function()error('FORMATTER_FAULT')end
                  end
                  local s=shared.CityProgressionStore
                  local visit=s.VisitCapital
                  visits=0
                  s.VisitCapital=function(...)
                   visits=visits+1
                   if visits==1 then error('CityProgressionStore.lua:123: STORE_VISIT_FAULT',0)end
                   return visit(...)
                  end
                  firstOK=pcall(cap.Reconcile,0)
                  cap.Reconcile(0)
                  cap.Reconcile(0)
                """)
                self.assertEqual(vm.globals().visits, 3)
                self.assertTrue(vm.globals().firstOK)
                self.assertEqual(vm.eval('cap.error'), 'STORE_VISIT_FAULT')
                vm.execute("""
                  local failure=cap.reconcileFailure
                  assert(failure.phase=='RECONCILE_VISIT' and failure.owner==0)
                  assert(failure.errorCode=='STORE_VISIT_FAULT' and failure.errorClass=='CONTRACT')
                  assert(failure.errorFile=='CityProgressionStore.lua' and failure.errorLine==123)
                """)
                vm.execute("assert(C.confirm() and moneyCalls==1)")

    def test_control_sign_and_settle_once(self):
        vm = capital()
        vm.execute("""
          assert(C.confirm() and moneyCalls==1)
          T.turn(10)
          cap.Reconcile(0)
          assert(C.contract().stage=='SETTLED' and moneyCalls==2)
        """)

    def test_matching_results_and_no_extra_store_reads(self):
        reference = None
        for name in PROFILES:
            with self.subTest(name=name):
                vm = variant(name)
                vm.execute("""
                  reads=0
                  local getter=Game.GetProperty
                  Game.GetProperty=function(...)reads=reads+1;return getter(...)end
                  before=T.writes()
                  assert(C.confirm(nil,'VENTURE') and moneyCalls==1 and rolls==1)
                  assert(not C.confirm(nil,'VENTURE','duplicate') and rolls==1)
                  local due=C.contract().due
                  T.turn(due-T.now())
                  local c=C.contract()
                  assert(c.stage=='SETTLED' and c.debited==c.balanceBefore-c.debitAfter)
                  assert(c.paid==c.creditActualAfter-c.creditBefore)
                  assert(c.creditActualAfter==balance and moneyCalls==2)
                  cap.Reconcile(0)
                  assert(moneyCalls==2 and rolls==1)
                """)
                self.assertEqual((vm.globals().reads, vm.eval('T.writes()-before')), (14, 7))
                if name == 'enabled':
                    reference = business(vm)
                    self.assertEqual(len(trace(vm, 'CAPITAL_SIGNED')), 1)
                    self.assertEqual(len(trace(vm, 'CAPITAL_SETTLED')), 1)
                    self.assertEqual(len(trace(vm, 'CAPITAL_MONEY')), 2)
                else:
                    self.assertEqual(business(vm), reference)
                if name in ('record', 'factory'):
                    self.assertGreater(vm.globals().calls, 0)
                if name == 'projection':
                    self.assertEqual(vm.globals().calls, 0)
        measure(self.id(), dict(configurations=len(PROFILES), reads=14, writes=7,
                                transfers=2, rolls=1))

    def test_failed_predebit_and_independent_city(self):
        reference = None
        for name in PROFILES:
            with self.subTest(name=name):
                vm = variant(name)
                vm.execute("""
                  T.failKey(T.key(source))
                  assert(not C.confirm() and moneyCalls==0)
                  local f=cap.lastRequest.failure
                  assert(f.phase=='DEBIT_INTENT_WRITE' and f.owner==0 and f.city==source:GetID())
                  assert(f.contractDomain=='DISTRICT_CAMPUS' and f.errorCode=='STORE_WRITE_UNCONFIRMED')
                  assert(f.writeStatus=='RETURNED' and f.readPoint=='POSTWRITE' and not f.savedMatches)
                  assert(f.diagnosticStatus==nil and f.diffPath==nil and f.expectedNumber==nil)
                  assert(C.view().stage=='HELD' and C.model.Same(f,C.view().failure))
                  cap.Refresh(0,source:GetID(),true)
                  assert(C.model.Same(f,C.view().failure))
                  assert(C.confirm(nil,nil,'other',other) and moneyCalls==1)
                """)
                if name == 'enabled':
                    reference = business(vm)
                    row, = trace(vm, 'CAPITAL_FAILURE', 'DEBIT_INTENT_WRITE')
                    self.assertEqual((row['diagnosticStatus'], row['diffPath'], row['diffCount']),
                                     ('COMPLETE','capital','1'))
                else:
                    self.assertEqual(business(vm), reference)
                if name == 'projection':
                    self.assertEqual(vm.globals().calls, 1)
                    row, = trace(vm, 'CAPITAL_FAILURE', 'DEBIT_INTENT_WRITE')
                    self.assertEqual((row['errorCode'], row['diagnosticStatus'], row['diagnosticErrorClass']),
                                     ('STORE_WRITE_UNCONFIRMED','ERROR','LUA_NIL'))
                    self.assertNotIn('PRIVATE', row['line'])

    def test_ambiguous_debit_retains_observation_without_replay(self):
        for failure in ('BEFORE','AFTER'):
            reference = None
            for name in ('enabled','neither','record'):
                with self.subTest(failure=failure, name=name):
                    vm = variant(name)
                    vm.execute("""
                      moneyFail=...
                      local before=balance
                      assert(not C.confirm() and C.contract().stage=='DEBIT_CALLING')
                      local detail=cap.lastRequest.failure
                      assert(detail.phase=='NATIVE_DEBIT' and detail.errorCode=='CAPITAL_MONEY_UNCONFIRMED')
                      assert(detail.submitStatus=='THREW' and detail.moneyReadStatus=='READABLE')
                      assert(not detail.moneyAccepted and not detail.readPoint)
                      assert(detail.balanceBefore==before and detail.balanceAfter==balance)
                      assert(detail.actualDelta==(moneyFail=='AFTER' and -before/4 or 0))
                      moneyFail=nil
                      cap.Reconcile(0)
                      assert(not C.confirm() and C.model.Same(C.view().failure,detail))
                      C.reload();cap.Reconcile(0);T.turn(10)
                      assert(C.contract().stage=='HELD' and moneyCalls==1 and balance==detail.balanceAfter)
                    """, failure)
                    if name == 'enabled':
                        reference = business(vm)
                    else:
                        self.assertEqual(business(vm), reference)

    def test_credit_receipt_failure_cold_reload_no_replay(self):
        for applied in (False, True):
            reference = None
            for name in ('enabled','neither','projection','record'):
                with self.subTest(applied=applied,name=name):
                    vm = variant(name)
                    vm.execute("""
                      local applied=...
                      assert(C.confirm())
                      local setter=Game.SetProperty
                      Game.SetProperty=function(o,k,v)
                       if k==T.key(source) and v.capital and v.capital.contracts.DISTRICT_CAMPUS.stage=='SETTLED'then
                        if applied then setter(o,k,v) end
                        error('CityProgressionStore.lua:912: STORE_INJECTED_CREDIT',0)
                       end
                       return setter(o,k,v)
                      end
                      T.turn(10)
                      local f=C.view().failure
                      assert(f.phase=='SETTLED_RECEIPT_WRITE' and f.errorCode=='STORE_INJECTED_CREDIT')
                      assert(f.moneyAccepted and f.actualDelta>0 and f.balanceAfter==balance)
                      assert(f.readPoint=='POSTWRITE' and f.writeStatus=='THREW' and f.savedMatches==applied)
                      assert(moneyCalls==2)
                    """, applied)
                    snapshot = business(vm)
                    if name == 'enabled':
                        reference = snapshot
                    else:
                        self.assertEqual(snapshot, reference)
                    cold = variant(name)
                    cold.globals().saved = lua_value(cold, snapshot['properties'])
                    cold.globals().balance = snapshot['balance']
                    cold.execute("""
                      for k,v in pairs(saved)do T.propsSet(k,v)end
                      C.reload();cap.Reconcile(0);T.turn(10);cap.Reconcile(0)
                      assert(C.contract().stage==(... and 'SETTLED' or 'HELD'))
                      assert(moneyCalls==0 and rolls==0)
                    """, applied)
                    self.assertEqual(cold.globals().balance, snapshot['balance'])

    def test_unreadable_treasury_keeps_the_call_and_read_failures_separate(self):
        for raised in (False, True):
            reference = None
            for name in ('enabled','neither','record'):
                with self.subTest(raised=raised,name=name):
                    vm = variant(name)
                    vm.execute("""
                      local raised=...
                      local raw=Players[0].GetTreasury
                      local before=balance
                      Players[0].GetTreasury=function()
                       local t=raw()
                       local change=t.ChangeGoldBalance
                       t.ChangeGoldBalance=function(self,amount)
                        change(self,amount)
                        if raised then error('CapitalInvestment.lua:201: attempt to call a nil value PRIVATE',0)end
                       end
                       if moneyCalls>0 then
                        t.GetGoldBalance=function()error('CapitalInvestment.lua:202: CAPITAL_READ_FAILED PRIVATE',0)end
                       end
                       return t
                      end
                      assert(not C.confirm() and moneyCalls==1 and balance<before)
                      local f=cap.lastRequest.failure
                      assert(f.phase=='NATIVE_DEBIT' and f.errorCode=='CAPITAL_MONEY_UNCONFIRMED')
                      assert(f.submitStatus==(raised and 'THREW' or 'RETURNED'))
                      assert(not f.moneyAccepted and f.moneyReadStatus=='UNKNOWN' and not f.balanceAfter and not f.actualDelta)
                      assert(f.moneyReadErrorCode=='CAPITAL_READ_FAILED' and f.moneyReadErrorClass=='CONTRACT')
                      assert(f.moneyReadErrorFile=='CapitalInvestment.lua' and f.moneyReadErrorLine==202)
                      if raised then
                       assert(f.callErrorClass=='LUA_NIL' and f.callErrorLine==201)
                      else
                       assert(not f.callErrorCode)
                      end
                      for _,value in pairs(f)do assert(type(value)~='string' or not value:find('PRIVATE'))end
                      Players[0].GetTreasury=raw
                      C.reload();cap.Reconcile(0);T.turn(10)
                      assert(C.contract().stage=='HELD' and moneyCalls==1)
                    """, raised)
                    if name == 'enabled':
                        reference = business(vm)
                    else:
                        self.assertEqual(business(vm), reference)

    def test_confirmed_source_loss_terminates_once(self):
        reference = None
        for name in ('enabled','neither','record'):
            with self.subTest(name=name):
                vm = variant(name)
                vm.execute("""
                  assert(C.confirm() and C.contract().sSource)
                  local after=balance
                  T.loss(research,3,901);cap.Reconcile(0);T.turn(10)
                  assert(C.contract().stage=='TERMINATED' and balance==after and moneyCalls==1)
                """)
                if name == 'enabled':
                    reference = business(vm)
                else:
                    self.assertEqual(business(vm), reference)

    def test_actual_panel_can_report_the_first_failure_without_detail(self):
        from test_reception_capital import scenario
        results = []
        for observe in (True,False):
            with self.subTest(observe=observe), legacy_source_observation():
                vm = scenario()
                vm.execute("""
                  assert(not SPCCapitalInvestmentDiagnostics)
                  if ... then
                   include('CapitalInvestmentDiagnostics')
                   SPCCapitalInvestmentDiagnostics.Start(P,capital)
                   assert(capital.OnResult)
                  end
                  Controls.Current.SetText=function(_,text)panelText=text end
                  assert(openPanel())
                  local s=shared.CityProgressionStore
                  s.WriteCapital=function()
                   s.CapitalState=function()error('STORE_INJECTED_HELD')end
                   error('STORE_INJECTED_PREDEBIT')
                  end
                  confirm()
                  local ack=receive('CAPITAL_CONFIRM')
                  assert(not ack.accepted and ack.reason=='STORE_INJECTED_PREDEBIT')
                  assert(Controls.Confirm.disabled and panelText:find('LOC_SPC_CAPITAL_PAUSE_INTENT',1,true))
                  assert(#payments==0 and capitalWrites==0)
                """, observe)
                results.append(plain(vm.eval('{panelText,capital.lastRequest,capital.views}')))
        self.assertEqual(*results)

    def test_prewrite_mismatch_does_not_expose_mutable_store_tables(self):
        vm = capital()
        vm.execute("""
          local record=cap.OnResult
          cap.OnResult=function(stage,info,read)
           if stage=='CAPITAL_FAILURE' and info.readPoint=='PREWRITE'then
            assert(info.writeStatus=='NOT_CALLED')
            local ta,a=read('actual');local tb,b=read('expected')
            assert(ta=='table' and tb=='table' and a==nil and b==nil)
            captured=read
           end
           record(stage,info,read)
          end
          local before=T.writes()
          local original=Game.GetProperty
          Game.GetProperty=function(o,k)
           local r=original(o,k)
           if k==T.key(source)then
            r=C.model.Copy(r);r.revision=r.revision+1
           end
           return r
          end
          assert(not C.confirm() and T.writes()==before and moneyCalls==0)
          assert(captured and not pcall(captured,'expected','revision'))
          local f=cap.lastRequest.failure
          assert(f.errorCode=='STORE_RECORD_STALE' and f.readPoint=='PREWRITE')
          assert(f.diffPath==nil and f.writeStatus=='NOT_CALLED')
        """)
        row, = trace(vm, 'CAPITAL_FAILURE','DEBIT_INTENT_WRITE')
        self.assertEqual(row['diffPath'], 'record.revision')
        self.assertEqual(int(row['actualNumber']), int(row['expectedNumber']) + 1)

    def test_unreadable_store_preserves_both_causes(self):
        for name in ('enabled','neither','projection','record'):
            with self.subTest(name=name):
                vm = variant(name)
                vm.execute("""
                  local original=Game.GetProperty
                  Game.GetProperty=function(o,k)
                   if k==T.key(source)then error('CityProgressionStore.lua:124: STORE_READ_FAULT',0)end
                   return original(o,k)
                  end
                  assert(not C.confirm() and moneyCalls==0)
                  local f=cap.lastRequest.failure
                  assert(f.errorCode=='STORE_RECORD_STALE' and f.readPoint=='PREWRITE')
                  assert(f.readStatus=='READ_ERROR' and f.recordType=='UNKNOWN' and not f.savedMatches)
                  assert(f.readErrorCode=='STORE_READ_FAULT' and f.readErrorClass=='CONTRACT')
                  assert(f.readErrorFile=='CityProgressionStore.lua' and f.readErrorLine==124)
                """)

    def test_activation_receipt_failure_keeps_debit_and_never_repeats_it(self):
        for name in ('enabled','neither','projection','record'):
            with self.subTest(name=name):
                vm = variant(name)
                vm.execute("""
                  local setter=Game.SetProperty
                  Game.SetProperty=function(o,k,v)
                   if k==T.key(source) and v.capital and v.capital.contracts.DISTRICT_CAMPUS.stage=='ACTIVE'then return end
                   return setter(o,k,v)
                  end
                  assert(not C.confirm() and moneyCalls==1)
                  local f=cap.lastRequest.failure
                  assert(f.phase=='ACTIVE_RECEIPT_WRITE' and f.moneyAccepted and f.actualDelta<0)
                  assert(f.balanceAfter==balance and f.readPoint=='POSTWRITE' and not f.savedMatches)
                  assert(f.errorCode=='STORE_WRITE_UNCONFIRMED' and C.model.Same(C.view().failure,f))
                  Game.SetProperty=setter
                  C.reload();cap.Reconcile(0);cap.Reconcile(0);T.turn(10)
                  assert(C.contract().stage=='HELD' and moneyCalls==1 and balance==f.balanceAfter)
                """)

    def test_repeated_held_refreshes_do_not_replay_or_depend_on_log_capacity(self):
        reference = None
        for name in ('enabled', 'neither', 'record'):
            with self.subTest(name=name):
                vm = variant(name)
                vm.execute("""
                  T.failKey(T.key(source))
                  assert(not C.confirm())
                  local prior,revision=T.writes(),cap.revision
                  for i=1,1000 do
                   assert(cap.Request(0,{Action='CAPITAL_REFRESH',CityID=source:GetID(),
                          Domain='DISTRICT_CAMPUS',Token='refresh'}))
                  end
                  assert(T.writes()==prior and moneyCalls==0 and rolls==0)
                  assert(C.view().failure.phase=='DEBIT_INTENT_WRITE' and cap.revision==revision)
                  assert(cap.lastRequest.viewStage=='HELD' and not cap.lastRequest.canSign)
                """)
                if name == 'enabled':
                    reference = business(vm)
                    vm.execute("""
                      local t=ExposedMembers.SPC_B205TrainingTrace
                      local limits=SPCExpeditionTrainingDiagnostics
                      assert(#t.entries<=limits.KEEP and t.suppressed>0)
                      assert(t.sequence<=limits.TURN_LIMIT+1)
                      for _,e in ipairs(t.entries)do assert(#e.line<=4096)end
                    """)
                    self.assertEqual(len(trace(vm, 'TRACE_THROTTLED')), 1)
                else:
                    self.assertEqual(business(vm), reference)
        measure(self.id(), dict(refreshes=1000, extra_writes=0, transfers=0, rolls=0))

    def test_one_pending_domain_retains_its_stage_until_the_next_quote(self):
        for name in ('enabled','neither','record'):
            with self.subTest(name=name):
                vm = variant(name)
                vm.execute("""
                  local sources=shared.NetworkBridge.CurrentCapitalSources
                  shared.NetworkBridge.CurrentCapitalSources=function(pid,c,kind)
                   if kind=='RESEARCH' then error('CAPITAL_NETWORK_PENDING',0)end
                   return sources(pid,c,kind)
                  end
                  local v=cap.Refresh(0,source:GetID())
                  local row=v.domains[1]
                  assert(not row.canSign and row.reason=='CAPITAL_NETWORK_PENDING')
                  assert(row.failure and row.failure.phase=='NETWORK_SOURCES')
                  assert(row.failure.owner==0 and row.failure.city==source:GetID())
                  assert(row.failure.contractDomain==row.id and row.failure.errorCode==row.reason)
                  assert(v.domains[2].canSign and v.domains[3].canSign)
                  assert(cap.Refresh(0,source:GetID()).revision==v.revision)
                  shared.NetworkBridge.CurrentCapitalSources=sources
                  v=cap.Refresh(0,source:GetID())
                  assert(v.domains[1].canSign and not v.domains[1].failure and moneyCalls==0)
                """)
                if name == 'enabled':
                    self.assertEqual(len(trace(vm,'CAPITAL_FAILURE','NETWORK_SOURCES')), 1)

    def test_postconfirmation_refresh_error_is_separate_from_the_transaction(self):
        for name in ('enabled','neither','record'):
            for committed in (True,False):
                with self.subTest(name=name,committed=committed):
                    vm = variant(name)
                    vm.execute("""
                      local committed=...
                      local refresh=cap.Refresh
                      cap.Refresh=function()error('CityProgressionStore.lua:303: STORE_REFRESH_FAILED',0)end
                      if not committed then T.failKey(T.key(source))end
                      assert(C.confirm()==committed)
                      local ack=cap.lastRequest
                      assert(ack.accepted==committed)
                      assert(ack.refreshFailure and ack.refreshFailure.phase=='CONFIRM_REFRESH')
                      assert(ack.refreshFailure.errorCode=='STORE_REFRESH_FAILED')
                      assert(ack.refreshFailure.errorFile=='CityProgressionStore.lua' and ack.refreshFailure.errorLine==303)
                      if committed then
                       assert(not ack.failure and ack.reason=='CAPITAL_READY' and C.contract().stage=='ACTIVE')
                      else
                       assert(ack.failure.phase=='DEBIT_INTENT_WRITE' and ack.reason=='STORE_WRITE_UNCONFIRMED')
                      end
                      cap.Refresh=refresh
                      cap.Refresh(0,source:GetID())
                      assert(not C.confirm() and moneyCalls==(committed and 1 or 0))
                    """, committed)
