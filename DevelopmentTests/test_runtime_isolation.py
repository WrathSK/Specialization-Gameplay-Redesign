"""Production entry points and removable observers. Faults here are injected, not native evidence."""

from collections import deque
import re
from unittest.mock import patch
from xml.etree import ElementTree as ET
import unittest

from refactor_harness import Context, PackageVFS, ROOT
from test_o7_runtime_gc import GC_NATIVE, NORMAL
from test_pu11_package_absence import NATIVE, mirror_bridge, scalars
import test_shared_diagnostics as diagnostics
from test_shared_diagnostics import credit_setup, service


ABSENT = ('throw', 'silent_nil')
PROFILES = ('enabled', 'disabled', *ABSENT)
GLOBALS = {'PerformanceCounters': 'SPCPerformance', 'RuntimeAuditCore': 'SPCRuntimeAudit'}
OBSERVERS = ('Probe', 'PerformanceCounters', 'DiagnosticLog', diagnostics.LOGGER,
             *diagnostics.OBSERVERS, 'CultureDiagnostics', 'ResearchManuscriptDiagnostics',
             'PlaytestBoundaryDiagnostics', 'OwnershipDiagnostics', 'CrewCompletionDiagnostics',
             'RuntimeAuditCore')
DEDICATED = ('RuntimeAudit', 'ErrorProbe')


def stripped(mode, *modules, interfaces=()):
    """Remove both file lists and dedicated registrations from an in-memory package."""
    if mode not in ABSENT:
        return PackageVFS()
    xml = ET.parse(ROOT / 'Mod/SpecializationP0.modinfo')
    removed = {m + '.lua' for m in modules}
    actions = xml.find('./InGameActions')
    for name in interfaces:
        action, = actions.findall(f"AddUserInterfaces[@id='SPC_{name}']")
        assert action.findtext('File') == 'UI/' + name + '.xml'
        actions.remove(action)
        removed.update(('UI/' + name + '.lua', 'UI/' + name + '.xml'))
    for part in ('./Files', './InGameActions/ImportFiles'):
        parent = xml.find(part)
        for path in removed:
            entry, = [e for e in parent.findall('File') if e.text == path]
            parent.remove(entry)
    assert removed.isdisjoint(e.text for e in xml.findall('.//File'))
    with patch('pathlib.Path.read_bytes', return_value=ET.tostring(xml.getroot())):
        profile = PackageVFS(missing_include=mode, forbidden_globals=[
            GLOBALS.get(name, 'SPC' + name) for name in modules])
    assert removed.isdisjoint(profile.files | profile.imports)
    return profile


def inject(vm, tag, module, script):
    """Modify the optional module after its code runs and before the owner attaches it."""
    load = vm.globals().include
    vm.execute("""
      target=...;faults=0
      function hit(label)
       if label==target and faults==0 then faults=1;error('INJECTED_'..label,0)end
      end
    """, tag)

    def include(name):
        result = load(name)
        if name == module:
            vm.execute(script)
        return result

    vm.globals().include = include


COUNTER_FAULTS = """
local m=SPCPerformance
local count,observe,flight=m.Count,m.Observe,m.Flight
function m.Count(key,...)hit(key);return count(key,...)end
function m.Observe(kind,key)hit(key);return observe(kind,key)end
function m.Flight(value)if value==1 then hit('flight')end;return flight(value)end
local create,prepare=m.New,m.PrepareMemoryObserver
function m.New()hit('new');return create()end
function m.PrepareMemoryObserver(...)
 hit('prepare')
 local record,attach=prepare(...)
 return function(...)hit('record');return record(...)end,
        function()hit('attach');return attach()end
end
"""


def entry(name, mode, *, profile=None, setup='', fault=None):
    ctx = Context(name, vfs=profile or stripped(mode, 'PerformanceCounters'))
    ctx.loads = deque(maxlen=512)
    ctx.execute(NATIVE + setup)
    if fault:
        inject(ctx, *fault)
    elif mode not in PROFILES:
        inject(ctx, mode, 'PerformanceCounters', COUNTER_FAULTS)
    ctx.load(name)
    if mode == 'disabled':
        ctx.execute("""
          if not ExposedMembers.SPC_Performance then ExposedMembers.SPC_Performance=SPCPerformance.New()end
          ExposedMembers.SPC_Performance.enabled=false
        """)
    return ctx


def joint(mode):
    return stripped(mode, *OBSERVERS, interfaces=DEDICATED)


def gameplay_cases(*faults):
    for mode in (*PROFILES, *faults):
        yield mode, None
    for mode in ABSENT:
        yield mode, joint(mode)


def gpp(ctx, *, transport_failure=False):
    ctx.execute("""
      ExposedMembers.SPC_P0={Version=SPCP0.VERSION,Lv2GPP={ready=true}}
      sent={};attempts=0
      function UI.RequestPlayerOperation(pid,op,p)
       attempts=attempts+1
       assert(pid==0 and op==1 and p.Action=='LV2_GPP_DIRTY')
       if fail then fail=false;error('TRANSPORT_INJECTED',0)end
       sent[#sent+1]=p
      end
      init();assert(#sent==1 and sent[1].FactsChanged)
      fail=...
      Events.CityWorkerChanged.Fire(7,9);publish();assert(attempts==1)
      for _,city in ipairs({4,5})do
       Events.CityWorkerChanged.Fire(0,city);publish()
       for i=1,8 do publish()end
      end
      assert(#sent==3 and sent[2].CityID==4 and sent[3].CityID==5)
      for i=2,3 do assert(sent[i].WorkerOnly and not sent[i].FactsChanged)end
      assert(sent[2].Token~=sent[3].Token)
      shutdown()
    """, transport_failure)
    return scalars(ctx.eval('sent'))


def route_pair(mode, profile=None):
    """Connect real Gameplay and background sender with an explicit scalar-only transport."""
    profile = profile or stripped(mode, 'PerformanceCounters')
    g = entry('Gameplay', mode, profile=profile)
    g.execute('Events.LoadScreenClose.Fire();publish()')
    u = entry('UI/BackgroundRoutes', mode, profile=profile)
    mirror_bridge(g, u)
    counters = scalars(g.eval('ExposedMembers.SPC_Performance'))
    if counters is not None:
        u.globals().ExposedMembers.SPC_Performance = u.table(counters)
    packets = []
    u.globals().UI.RequestPlayerOperation = lambda pid, op, p: packets.append(scalars(p))
    u.execute('turn=...;init()', g.eval('turn'))
    assert len(packets) == 1 and u.eval('ExposedMembers.SPC_NetworkRequestInFlight')
    if mode == 'route_metric':
        # Fail the actual metric write once, whether inline or dispatched to the observer.
        g.execute("""
          local counter=ExposedMembers.SPC_Performance
          counter.revision=nil
          setmetatable(counter,{__newindex=function(t,k,v)
           if k=='revision'then hit('route_metric')end
           rawset(t,k,v)
          end})
        """)
    g.execute('GameEvents.SPC_P0_Request.Fire(0,...);publish()', g.table(packets[0]))
    mirror_bridge(g, u)
    u.execute('for i=1,100 do publish()end')
    assert len(packets) == 1 and not u.eval('ExposedMembers.SPC_NetworkRequestInFlight')
    assert g.eval('ExposedMembers.SPC_P0.NetworkBridge.TransactionCurrent(0)')
    u.execute('shutdown();assert(not ExposedMembers.SPC_NetworkRequestInFlight)')
    return g, u, packets


class CounterIsolation(unittest.TestCase):
    def test_counter_faults_cannot_prevent_route_send_or_proof(self):
        expected = None
        for mode in (*PROFILES, 'net_send', 'net_receive', 'publication', 'route_metric', 'flight'):
            with self.subTest(mode=mode):
                g, u, packets = route_pair(mode)
                proof = scalars(g.eval('ExposedMembers.SPC_P0.NetworkBridge.players[0].acceptedSeq'))
                self.assertEqual(proof, packets[0]['Seq'])
                if expected is None:
                    expected = packets
                self.assertEqual(packets, expected)
                if mode not in PROFILES:
                    self.assertEqual(g.eval('faults') + u.eval('faults'), 1)
                if mode == 'enabled':
                    g.execute("""
                      local m=ExposedMembers.SPC_Performance
                      assert(m.entries.net_receive.total==1 and m.entries.publication.total==1)
                      assert(m.revision==ExposedMembers.SPC_P0.NetworkBridge.players[0].revision and m.routes==0)
                    """)
                    u.execute("""
                      local m=ExposedMembers.SPC_Performance
                      assert(m.entries.net_send.total==1 and m.peakInflight==1 and m.inflight==0)
                    """)

    def test_metric_reports_route_count_and_only_clears_count_on_experiment_stop(self):
        g, _, _ = route_pair('enabled')
        g.execute("""
          local s=ExposedMembers.SPC_P0
          local m=ExposedMembers.SPC_Performance
          local seq=s.NetworkBridge.players[0].acceptedSeq
          SPCPerformance.Routes(7,3)
          assert(m.revision==7 and m.routes==3)
          s.NetworkIsolation={Active=function(pid)return pid==0 end}
          assert(s.NetworkBridge.ExperimentalStop(0))
          assert(m.routes==0 and m.revision==7)
          assert(not s.NetworkBridge.TransactionCurrent(0) and s.NetworkBridge.players[0].acceptedSeq==seq)
        """)

    def test_memory_read_fault_does_not_abort_later_listeners(self):
        ctx = Context(vfs=PackageVFS())
        ctx.execute(NATIVE)
        ctx.load('PerformanceCounters')
        ctx.execute("""
          local d={AutoGC={enabled=true,collections=0}}
          local p={Field=function(obj,name)return obj[name]end,IsTestPlayer=function()return true end}
          local fail=false;local faults=0;local later=0
          local _,attach=SPCPerformance.PrepareMemoryObserver(p,shared,d,function()
           if fail then fail=false;faults=faults+1;error('HEAP_READER',0)end
           return 10
          end)
          attach();d.Read(0,true)
          for _,name in ipairs({'PlayerTurnActivated','CityTransfered','GameCoreEventPublishComplete'})do
           Events[name].Add(function()later=later+1 end)
          end
          fail=true;Events.PlayerTurnActivated.Fire(0)
          fail=true;Events.CityTransfered.Fire(0,1,7)
          Events.CityTransfered.Fire(0,2,7)
          fail=true;publish();publish()
          assert(faults==3 and later==5)
        """)

    def test_two_worker_changes_survive_observer_failure(self):
        expected = None
        for mode in (*PROFILES, 'worker_local', 'send', 'sent'):
            with self.subTest(mode=mode):
                ctx = entry('UI/GPPRefresh', mode)
                # Arm only after the context's initial packet, so the fault is on city 4.
                if mode not in PROFILES:
                    ctx.execute("""
                      local initialize,tag=init,target;target=nil
                      function init()initialize();target=tag end
                    """)
                sent = gpp(ctx)
                if expected is None:
                    expected = sent
                self.assertEqual(sent, expected)
                self.assertEqual(ctx.eval('attempts'), 3)
                if mode not in PROFILES:
                    self.assertEqual(ctx.eval('faults'), 1)

    def test_worker_focus_and_audit_use_the_runtime_observer_boundary(self):
        for mode, profile in gameplay_cases('CityWorkerChanged', 'CityFocusChanged', 'CHECK_OBSERVER'):
            with self.subTest(mode=mode, joint=profile is not None):
                ctx = entry('Gameplay', mode, profile=profile)
                ctx.execute("""
                  local shared=ExposedMembers.SPC_P0
                  local facts=shared.NativeFacts;local workers=facts.Workers
                  local seen={}
                  facts.Workers=function(s,cause)
                   seen[#seen+1]={s.player,s.city,cause}
                   return workers(s,cause)
                  end
                  Events.CityWorkerChanged.Fire(0,4);Events.CityFocusChanged.Fire(0,7)
                  assert(#seen==2 and seen[1][1]==0 and seen[1][2]==4 and seen[1][3]=='NATIVE_WORKER_CHANGED')
                  assert(seen[2][1]==0 and seen[2][2]==nil and seen[2][3]=='NATIVE_FOCUS_CHANGED')
                  assert(not facts.errors.WORKERS)
                  local state={ready=true};local count=0
                  local audit=SPCRuntimeWork.NewAudit(SPCP0,shared,state,'CHECK_OBSERVER',function()count=count+1 end)
                  assert(audit({player=0}) and audit({player=0}) and not state.busy and not state.auditError and count==2)
                """)
                if mode not in PROFILES:
                    self.assertEqual(ctx.eval('faults'), 1)

    def test_real_dispatch_deduplication_and_order(self):
        for mode in (*PROFILES, 'scope_dispatch', 'PlayerTurnActivated'):
            with self.subTest(mode=mode):
                ctx = entry('Gameplay', mode)
                ctx.execute("""
                  local source=eventSource();local seen={}
                  SPCRuntimeWork.Hook(SPCP0,source,'PlayerTurnActivated',function(scope)
                   seen[#seen+1]=scope.player
                  end)
                  source.PlayerTurnActivated.Fire(0);source.PlayerTurnActivated.Fire(0)
                  source.PlayerTurnActivated.Fire(1);turn=turn+1;source.PlayerTurnActivated.Fire(0)
                  assert(#seen==3 and seen[1]==0 and seen[2]==1 and seen[3]==0)
                """)
                if mode not in PROFILES:
                    self.assertEqual(ctx.eval('faults'), 1)

    def test_real_writes_returns_and_original_exception(self):
        for mode, profile in gameplay_cases('building_check', 'building_create', 'building_remove', 'property_write'):
            with self.subTest(mode=mode, joint=profile is not None):
                ctx = entry('Gameplay', mode, profile=profile)
                ctx.execute("""
                  local P=SPCP0;local f=ExposedMembers.SPC_P0.EffectiveFacts
                  assert(P.FactReadService==f)
                  local v=f.Version();local r=ExposedMembers.SPC_RuntimeUIRevision or 0
                  local native={reads=0,writes=0}
                  function native:HasBuilding(i)self.reads=self.reads+1;return i==12 end
                  function native:CreateBuilding(i)
                   assert(select(3,f.DistrictWriteVersion(0,1)))
                   self.writes=self.writes+1;return nil,i,nil
                  end
                  function native:RemoveBuilding(i)
                   self.writes=self.writes+1;return false,i
                  end
                  function native:SetProperty(k,value)
                   self.writes=self.writes+1;self[k]=value
                   if value==1 then error('APPLIED_THEN_THROW',0)end
                  end
                  assert(P.HasBuilding(native,12) and native.reads==1)
                  local function verify(...)assert(select('#',...)==3 and select(1,...)==nil and select(2,...)==12)end
                  verify(P.CreateBuilding(native,12))
                  local ok,id=P.RemoveBuilding(native,12);assert(ok==false and id==12)
                  local success,err=pcall(P.SetProperty,native,'value',1)
                  assert(not success and err=='APPLIED_THEN_THROW' and native.value==1)
                  assert(not select(3,f.DistrictWriteVersion(0,1)) and f.Version()==v+6)
                  assert(ExposedMembers.SPC_RuntimeUIRevision==r+2)
                  P.SetProperty(native,'value',2)
                  assert(native.value==2 and native.writes==4 and f.Version()==v+8)
                  assert(ExposedMembers.SPC_RuntimeUIRevision==r+3)
                """)
                if mode not in PROFILES:
                    self.assertEqual(ctx.eval('faults'), 1)

    def test_wonder_history_survives_counter_failure_and_reload(self):
        vm = service(mode='throw')
        credit_setup(vm)
        inject(vm, 'property_write', 'PerformanceCounters', COUNTER_FAULTS)
        vm.execute("""
          include('RuntimeCore')
          P.SetProperty=SPCP0.SetProperty
          SPCP0.FactReadService=shared.EffectiveFacts
          H.wonder(c,1);H.wonder(c,1);H.wonder(c,3)
          assert(faults==1 and H.historyWrites==3);checkHistory()
          H.reload();checkHistory();assert(H.historyWrites==3)
        """)

    def test_gc_uses_transport_guard_and_own_budget(self):
        expected = None
        for mode, profile in gameplay_cases('new', 'prepare', 'record', 'attach'):
            with self.subTest(mode=mode, joint=profile is not None):
                ctx = entry('Gameplay', mode, profile=profile, setup=GC_NATIVE)
                ctx.execute(NORMAL)
                outcomes = scalars(ctx.eval('outcomes'))
                if expected is None:
                    expected = outcomes
                self.assertEqual(outcomes, expected)
                if mode not in PROFILES:
                    self.assertEqual(ctx.eval('faults'), 1)


LOG_PROFILES = (*PROFILES, 'factory', 'emit')
LOG_FAULTS = """
local m=SPCDiagnosticLog
local create=m.For
function m.For(...)
 if target=='disabled' then return nil end
 hit('factory')
 local write=create(...)
 return function(...) hit('emit');return write(...)end
end
"""


def logging_entry(name, mode):
    fault = (mode, 'DiagnosticLog', LOG_FAULTS) if mode in ('disabled', 'factory', 'emit') else None
    return entry('UI/' + name, 'enabled', profile=stripped(mode, 'DiagnosticLog'), fault=fault)


DIALOGUE_SETUP = """
data={Version=SPCP0.VERSION,Dialogue={generation=1,seq={},ready=true},
 GreatWorkFacts={epoch=1,ack=0,inputRevision=10}}
ExposedMembers.SPC_P0=data
sent={}
function UI.RequestPlayerOperation(pid,op,p)
 assert(pid==0 and op==1 and p.Action=='DIALOGUE_SAMPLE')
 sent[#sent+1]=p
 if not hold then data.Dialogue.seq[pid]=p.Seq;data.GreatWorkFacts.ack=p.Seq;data.GreatWorkFacts.acceptedSeq=p.Seq end
end
public=ExposedMembers.SPC_DialogueBackground
"""


class UILogIsolation(unittest.TestCase):
    def check_observer(self, ctx, mode):
        if mode in ('factory', 'emit'):
            self.assertEqual(ctx.eval('faults'), 1)
        elif mode in ABSENT:
            self.assertIsNone(ctx.globals().SPCDiagnosticLog)
            self.assertTrue(any(r['module'] == 'DiagnosticLog.lua' and r['status'] == 'NOT_PACKAGED'
                                for r in ctx.loads))
        if mode in (*ABSENT, 'disabled', 'factory'):
            self.assertIsNone(ctx.eval('ExposedMembers.SPC_UILog'))

    def test_gpp_first_cause_retry_limit_and_next_city(self):
        for mode in LOG_PROFILES:
            with self.subTest(mode=mode):
                ctx = logging_entry('GPPRefresh', mode)
                ctx.execute("""
                  ExposedMembers.SPC_P0={Version=SPCP0.VERSION,Lv2GPP={ready=true}}
                  calls=0;packets={}
                  function UI.RequestPlayerOperation(pid,op,p)
                   calls=calls+1;packets[calls]=p
                   if calls==2 then error('FIRST_SEND_FAILURE',0)end
                   if calls==3 or calls==4 then error('LATER_SEND_FAILURE',0)end
                  end
                  init()
                  Events.CityWorkerChanged.Fire(0,4)
                  for i=1,1000 do publish()end
                  assert(calls==4)
                  for i=2,4 do assert(packets[i].CityID==4 and packets[i].WorkerOnly)end
                  Events.CityWorkerChanged.Fire(0,5);publish();publish()
                  -- City 4 is still dirty. Merge with city 5, then narrow after success.
                  assert(calls==5 and packets[5].CityID==nil and packets[5].WorkerOnly)
                  Events.CityWorkerChanged.Fire(0,5);publish();publish()
                  assert(calls==6 and packets[6].CityID==5 and packets[6].WorkerOnly)
                  local f=ExposedMembers.SPC_GPPRefreshFailure
                  assert(f.owner==0 and f.city==4 and f.phase=='GPP_SEND' and f.token==packets[2].Token)
                  assert(f.error=='FIRST_SEND_FAILURE' and f.workerOnly and not f.factsChanged)
                """)
                self.check_observer(ctx, mode)
                if mode == 'enabled':
                    ctx.execute("""
                      local rows=ExposedMembers.SPC_UILog.GPPRefresh.rows
                      assert(rows['[SPC][B035][GPP_SEND_ERROR] FIRST_SEND_FAILURE'].count==1)
                      assert(rows['[SPC][B035][GPP_SEND_ERROR] LATER_SEND_FAILURE'].count==2)
                    """)
                ctx.execute("""
                  shutdown();publish()
                  assert(not ExposedMembers.SPC_GPPRefreshFailure and Events.CityWorkerChanged.Count()==0)
                """)

    def test_gpp_reentrant_worker_merge_survives_failed_log(self):
        ctx = logging_entry('GPPRefresh', 'emit')
        ctx.execute("""
          ExposedMembers.SPC_P0={Version=SPCP0.VERSION,Lv2GPP={ready=true}}
          packets={}
          function UI.RequestPlayerOperation(pid,op,p)
           packets[#packets+1]=p
           if #packets==2 then Events.CityWorkerChanged.Fire(0,5);error('MERGED_FAILURE',0)end
          end
          init();Events.CityWorkerChanged.Fire(0,4);publish();publish();publish()
          assert(faults==1 and #packets==3)
          assert(packets[2].CityID==4 and packets[3].CityID==nil and packets[3].WorkerOnly)
          assert(ExposedMembers.SPC_GPPRefreshFailure.error=='MERGED_FAILURE')
          shutdown()
        """)

    def test_dialogue_retains_first_error_releases_busy_and_delivers_next_input(self):
        for mode in LOG_PROFILES:
            with self.subTest(mode=mode):
                ctx = logging_entry('DialogueRefresh', mode)
                ctx.execute(DIALOGUE_SETUP + """
                  local collect=SPCGreatWorkFacts.Collector
                  function SPCGreatWorkFacts.Collector()
                   SPCGreatWorkFacts.Collector=collect;error('GW_FIRST_COLLECTOR_ERROR',0)
                  end
                  init()
                  assert(public.state=='ERROR' and public.collectionError=='GW_FIRST_COLLECTOR_ERROR')
                  assert(#sent==0)
                  data.GreatWorkFacts.inputRevision=11;publish()
                  data.GreatWorkFacts.inputRevision=12;publish()
                  for i=1,100 do publish()end
                  assert(public.scans==2 and public.sends==2 and public.retries==0 and public.state=='IDLE')
                  assert(#sent==2 and sent[1].FactsInput==11 and sent[2].FactsInput==12)
                  assert(sent[2].Seq>sent[1].Seq and public.collectionError==nil)
                  local f=public.lastFailure
                  assert(f.phase=='DIALOGUE_REFRESH' and f.owner==0 and f.inputRevision==10)
                  assert(f.epoch==1 and f.generation==1 and f.error=='GW_FIRST_COLLECTOR_ERROR')
                """)
                self.check_observer(ctx, mode)
                if mode == 'enabled':
                    ctx.execute("""
                      local rows=ExposedMembers.SPC_UILog.DialogueRefresh.rows
                      assert(rows['[SPC][K][UI] GW_FIRST_COLLECTOR_ERROR'].count==1)
                    """)
                ctx.execute("""
                  shutdown();publish()
                  assert(not ExposedMembers.SPC_DialogueBackground and Events.GreatWorkMoved.Count()==0)
                """)

    def test_dialogue_unchanged_transport_ack_and_retry_budget(self):
        expected = None
        for mode in (*PROFILES, 'factory'):
            with self.subTest(mode=mode):
                ctx = logging_entry('DialogueRefresh', mode)
                ctx.execute(DIALOGUE_SETUP + """
                  hold=true;init()
                  for i=1,1000 do publish()end
                  assert(public.state=='ACK_TIMEOUT' and public.scans==1 and public.sends==3 and public.retries==2)
                  assert(sent[1].Token==sent[2].Token and sent[2].Token==sent[3].Token)
                  hold=false;data.GreatWorkFacts.inputRevision=11;publish();publish()
                  assert(public.state=='IDLE' and public.scans==2 and public.sends==4)
                  assert(sent[4].FactsInput==11 and sent[4].Token~=sent[1].Token)
                  shutdown()
                """)
                self.check_observer(ctx, mode)
                result = scalars(ctx.eval('sent'))
                if expected is None:
                    expected = result
                self.assertEqual(result, expected)


# Production UI roots, including native extension points and both production panel bases.
UI_ROOTS = (
    'BackgroundRoutes', 'CapitalInvestmentPanel', 'CityPotential', 'CommercePanel',
    'CrewProjectOrder', 'DevelopmentInvestmentPanel', 'DialogueRefresh', 'ExpeditionSpyActivity',
    'ExpeditionSpyWindow', 'ExpeditionTrainingName', 'GPPRefresh', 'IndustryRefresh', 'Institutions',
    'ManagementCapacityPreview', 'P0Panel', 'ResearchCrossRefresh', 'UnitPanelActions',
    'UnitSites', 'UnitTargetMarkers', 'GreatWorksOverview_SPCMeaning',
)
UI_ACTIONS = {
    'BackgroundRoutes': ['NETWORK_PUSH'], 'DialogueRefresh': ['DIALOGUE_SAMPLE'] * 2,
    'GPPRefresh': ['LV2_GPP_DIRTY'] * 3, 'IndustryRefresh': ['INDUSTRY_BASE'] * 2,
    'P0Panel': ['SPECIALISTS', 'CULTURE_INSIGHTS_READ'],
    'ResearchCrossRefresh': ['RESEARCH_CROSS_SAMPLE'] * 2,
}

# Native controls and base panels only. No hidden frame is advanced or rendered.
UI_SHAPE = """
local function noop()end
local function none()return nil end
local function zero()return 0 end
local function no()return false end
local widget={callbacks={}}
function widget:RegisterCallback(key,fn)self.callbacks[key]=fn end
function widget:SetText(text)self.text=text end
function widget:SetHide(hide)self.hidden=hide end
function widget:IsHidden()return self.hidden~=false end
widget.Stop=noop;widget.SetDisabled=noop;widget.SetToolTipString=noop;widget.SetTexture=noop
widget.SetSizeY=noop;widget.SetSizeX=noop;widget.SetOffsetY=noop;widget.SetOffsetX=noop
widget.GetSizeX=zero;widget.GetSizeY=zero
widget.CalculateSize=noop;widget.ReprocessAnchoring=noop;widget.GetChildren=function()return {}end
local function control()return setmetatable({callbacks={}},{__index=widget})end
Controls=setmetatable({},{__index=function(t,k) local w=control();t[k]=w;return w end})
ContextPtr.SetHide=widget.SetHide;ContextPtr.IsHidden=widget.IsHidden
ContextPtr.LookUpControl=none
ContextPtr.SetUpdate=function(_,fn)frame=fn end;ContextPtr.ClearUpdate=function()frame=nil end
ContextPtr.SetInputHandler=function(_,fn)input=fn end
Mouse={eLClick=1,eRClick=2,eMouseEnter=3,eMouseExit=4}
UILens={CreateLensLayerHash=function()return 17 end}
InstanceManager={new=function()return {ResetInstances=noop,DestroyInstances=noop}end}
UIManager={IsInPopupQueue=no,DequeuePopup=noop}
UI.GetHeadSelectedCity=none;UI.GetHeadSelectedUnit=none;UI.GetInterfaceMode=zero
function GetDataHelper()return {ProjectItems={}}end
GetData=GetDataHelper

GameConfiguration.GetValue=function()return heroes end
Players[0].GetDistricts=Players[0].GetCities
nativeShutdowns=0
function OnShutdown()nativeShutdowns=nativeShutdowns+1 end
"""
UI_PULSES = """
local function sample()return {generation=1,sampleRevision=1,ready=true,responses={}}end
data={Version=SPCP0.VERSION,Dialogue={generation=1,seq={},ready=true},GreatWorkFacts={epoch=1,ack=0,inputRevision=1},
 Lv2GPP={ready=true},IndustrySupport=sample(),ResearchCross=sample(),
 NetworkBridge={ready=true,epoch=1,players={}}}
ExposedMembers.SPC_P0=data
packets={}
function UI.RequestPlayerOperation(pid,op,p)
 assert(pid==0 and op==PlayerOperations.EXECUTE_SCRIPT)
 packets[#packets+1]=p.Action
 if p.Action=='DIALOGUE_SAMPLE' then data.Dialogue.seq[pid]=p.Seq;data.GreatWorkFacts.ack=p.Seq;data.GreatWorkFacts.acceptedSeq=p.Seq end
 local sample=p.Action=='INDUSTRY_BASE' and data.IndustrySupport or p.Action=='RESEARCH_CROSS_SAMPLE' and data.ResearchCross
 if sample then sample.responses[pid]={seq=p.Seq,generation=p.Generation,epoch=p.ClientEpoch,status='ACCEPTED'}end
 if p.Action=='NETWORK_PUSH' then
  data.NetworkBridge.players[pid]={seq=p.Seq,acceptedSeq=p.Seq,revalidation='VERIFIED',signal=p.Signal,routes={},fingerprint=''}
 end
end
if init then init()end
publish()
Events.LoadScreenClose.Fire();publish()
Events.CityWorkerChanged.Fire(0,4)
data.GreatWorkFacts.inputRevision=2
publish();publish()
"""
SELECT_CITY = """
UI.GetHeadSelectedCity=function()return {GetID=function()return 4 end,GetOwner=function()return 0 end}end
"""

# This context subscribes only to the selected overview. No engine hook,
# action or frame is needed to construct the empty network section.
DETAILS_CONTROLS = """
local function noop()end
Controls.NetworkSwitch={SetDisabled=noop,SetToolTipString=noop,GetTextButton=function()return Controls.NetworkStateText end}
function Controls.NetworkSwitch:RegisterCheckHandler(fn)self.click=fn end
function Controls.NetworkSwitch:SetCheck(v)self.checked=v end
Controls.NetworkTotal.SetColorByName=noop
Controls.InstitutionContainer.ChangeParent=noop
local parent={GetChildren=function()return {Controls.InstitutionContainer}end,
 CalculateSize=noop,ReprocessAnchoring=noop,CalculateInternalSize=noop,DestroyChild=noop}
ContextPtr.LookUpControl=function()return parent end
function InstanceManager:new(template)
 return {ResetInstances=noop,DestroyInstances=noop,GetInstance=function()
  assert(template=='NetworkNoteInstance')
  return {Top=Controls.Top,Heading=Controls.Heading,Body=Controls.Body,Empty=Controls.Empty}
 end}
end
"""

DETAILS_CLICK = """
local city={GetOwner=function()return 0 end,GetID=function()return 4 end,
 GetX=function()return 8 end,GetY=function()return 9 end}
local b={owner=0,city=4,x=8,y=9,enabled=false,cost=0,charged={},preview={},destinations={},
 hasRoute=false,rows={},token='TENURE',revision=5,epoch=1,turn=Game.GetCurrentGameTurn()}
data.NetworkReception={ready=true,views={['0:4']=b}}
UI.GetHeadSelectedCity=function()return city end
local requests=0
UI.RequestPlayerOperation=function(pid,op,p)
 assert(pid==0 and op==PlayerOperations.EXECUTE_SCRIPT and p.OnStart=='SPC_SetNetworkReception')
 assert(p.CityID==4 and p.Revision==5 and p.Token=='TENURE' and p.Enabled==1)
 requests=requests+1
end
LuaEvents.SPC_InstitutionOverview({City=city},{owner=0,cityID=4,x=8,y=9,specialization='NONE',network=b})
assert(requests==0 and Controls.NetworkSwitch.checked==false)
assert(Controls.NetworkSwitch:GetTextButton().text)
Controls.NetworkSwitch.click(true)
assert(requests==1 and Controls.NetworkSwitch.checked==false)
"""


def ui_root(name, profile, base=None):
    vm = Context('UI/' + name, vfs=profile)
    vm.loads = deque(maxlen=512)
    vm.execute(NATIVE + UI_SHAPE)
    if name == 'Institutions':
        vm.execute(DETAILS_CONTROLS)
    if name == 'GreatWorksOverview_SPCMeaning':
        vm.execute("""
          function HasCapability(name)return name=='CAPABILITY_GREAT_WORKS_VIEW'end
          function Initialize()ContextPtr:SetShutdown(OnShutdown)end
        """)
    native = []
    load = vm.globals().include

    def include(dep):
        if dep in ('InstanceManager', 'SupportFunctions'):
            return
        if dep in ('ProductionPanel', 'ProductionPanel_Babylon_Heroes', 'DL_ProductionPanel'):
            native.append(dep)
            return
        if dep + '.lua' not in profile.files and 'UI/' + dep + '.lua' in profile.files:
            dep = 'UI/' + dep
        return load(dep)

    vm.globals().include = include
    vm.globals().heroes = base == 'ProductionPanel_Babylon_Heroes'
    official = base in ('ProductionPanel', 'ProductionPanel_Babylon_Heroes')
    vm.load('UI/SPCProductionPanelOfficial' if official else 'UI/' + name)
    if name == 'GreatWorksOverview_SPCMeaning':
        vm.execute("Initialize()")
    assert native == ([base] if base else [])
    vm.execute(UI_PULSES)
    return vm


MANUAL = """
reports=ExposedMembers.SPC_P0;logs={};historyReads=0;workerReads=0;stageFaults=0;diagnosticFaults=0
function print(text)
 if text:find('N1_INSIGHT',1,true)then
  if breakLogs then diagnosticFaults=diagnosticFaults+1;error('INJECTED_INSIGHT_SINK',0)end
  logs[#logs+1]=text
 elseif text:find('[GAMEPLAY]',1,true)and breakLogs then
  stageFaults=stageFaults+1;error('INJECTED_STAGE_SINK',0)
 end
end
city={GetID=function()return 4 end,GetOwner=function()return 0 end,GetName=function()return 'Archive' end,
 GetX=function()return 1 end,GetY=function()return 3 end,GetProperty=function()return 7 end,
 GetBuildings=function()return {HasBuilding=function()return false end}end}
local player=Players[0]
local cities=player:GetCities()
function cities:FindID(id)if missing then error('CITY_LOOKUP',0)end;if id==4 then return city end end
local dist={GetCity=function()return city end,GetType=function()return 22 end,
 GetX=city.GetX,GetY=city.GetY,IsComplete=function()return true end}
function player:GetDistricts()
 return {Members=function()return ipairs({dist})end}
end
GameInfo.Districts[22]={DistrictType='DISTRICT_CAMPUS',RequiresPopulation=true}
Map=Map or {}
Map.GetPlot=function()return {GetWorkerCount=function()
 workerReads=workerReads+1
 if failWorkers then error('NATIVE_WORKER_READ',0)end
 return 2
end}end
function reports.CityProgressionStore.ReadExpeditionInsights(pid,c)
 assert(pid==0 and c==city)
 historyReads=historyReads+1
 if unknown then return nil,'EXPEDITION_INSIGHTS_ISOLATED' end
 return {['CIVILIZATION_SPC_AMERICA:WORKS']={civ='CIVILIZATION_SPC_AMERICA',category='WORKS'},
  ['CIVILIZATION_OTHER:PLACES']={civ='CIVILIZATION_OTHER',category='PLACES'}}
end
"""
KNOWN_NETWORK = """
local r=SPCNetworkInput.Reference(city)
local tourism=reports.CultureInsightsTourism
tourism.ready=true
tourism.records['0:4']={n=1,reference=r}
local network=reports.CultureNetwork
network.ready=true
network.records['0:4']={n=2,reference=r,plot=34}
Map.GetPlotByIndex=function(id)assert(id==34);return Map.GetPlot(1,3)end
"""
PROBE_FAULTS = """
if target=='disabled' then SPCProbe=nil
elseif target=='factory' then hit(target)
elseif target=='observer' then
 local function fail()faults=faults+1;error('INJECTED_PROBE',0)end
 SPCProbe.History=function(_,_,_,_,keys)
  if keys then keys[1]='MUTATED';mutatedHistory=true end
  fail()
 end
 SPCProbe.NetworkWait=function(v)v.reason='MUTATED';v.networkLayer='MUTATED';mutatedWait=true;fail()end
 SPCProbe.Tourism=fail;SPCProbe.Network=fail;SPCProbe.Stage=fail
end
"""


def full_game(profile, mode='enabled'):
    """Use the current catalog and all production startup code. Fault only the optional observer."""
    def attach(vm, _mode, load):
        vm.loads = deque(maxlen=512)
        if mode in ('disabled', 'factory', 'observer'):
            inject(vm, mode, 'Probe', PROBE_FAULTS)

    with patch.object(diagnostics, 'package', return_value=profile), \
            patch.object(diagnostics, 'fault_loader', attach):
        return diagnostics.gameplay('enabled')


def connect_panel(game, panel):
    """Simulate a synchronous native request and expose only the production response scalars."""
    packets = []

    def send(pid, operation, packet):
        payload = scalars(packet)
        assert (pid, operation, payload['CityID'], payload['OnStart']) == (0, 1, 4, 'SPC_P0_Request')
        packets.append(payload)
        game.execute('GameEvents.SPC_P0_Request.Fire(0,...)', game.table(payload))
        for key in ('RequestToken', 'LastToken', 'Stage', 'FailureAt', 'Snapshot'):
            panel.globals().data[key] = scalars(game.globals().reports[key])

    panel.globals().UI.RequestPlayerOperation = send
    panel.execute(SELECT_CITY)
    return packets


class ProductionSeparation(unittest.TestCase):
    def check_loads(self, vm):
        self.assertEqual(vm.load_counts['attempts'], len(vm.loads))
        self.assertEqual(vm.load_counts['failed'], 0)
        missing = {r['module'] for r in vm.loads if r['status'] != 'COMPLETED'}
        self.assertLessEqual(missing, {n + '.lua' for n in OBSERVERS})
        self.assertTrue(missing.isdisjoint(vm.vfs.files - vm.vfs.absent))
        self.assertEqual(sum(r['module'] == 'RuntimeCore.lua' for r in vm.loads), 1)
        for name in vm.vfs.forbidden_globals:
            self.assertIsNone(vm.globals()[name], name)
        vm.execute('assert(SPCP0.IsTestPlayer(0))')

    def test_one_production_table_per_context_and_all_startup_records(self):
        sources = {p.relative_to(ROOT/'Mod').with_suffix('').as_posix(): p.read_text()
                   for p in (ROOT/'Mod').rglob('*.lua')}
        for module, expected in [('Probe', {'Gameplay'}), ('SelectedCityReports', {'Gameplay'}),
                                 ('RuntimeCore', {'Gameplay', *('UI/'+n for n in UI_ROOTS)})]:
            pattern = r"""include\(\s*["']""" + module + r"""["']\s*\)"""
            self.assertEqual({k for k, s in sources.items() if re.search(pattern, s)}, expected)
        expected = None
        for mode in (*PROFILES, 'factory', 'observer'):
            with self.subTest(mode=mode):
                vm = full_game(joint(mode), mode)
                self.check_loads(vm)
                states = {k: v.state for k, v in vm.eval('services.StartStatus').items()}
                self.assertEqual(len(states), 63)
                self.assertEqual(set(states.values()), {'OK'})
                if expected is None:
                    expected = states
                self.assertEqual(states, expected)
                vm.execute("""
                  assert(SPCP0.FactReadService==services.EffectiveFacts)
                  assert(not SPCP0.Snapshot and not SPCP0.CityRoleFacts and not SPCP0.FocusProbe)
                  Events.LoadScreenClose.Fire();publish();Events.PlayerTurnActivated.Fire(0);publish()
                  assert(services.CultureMeaning.gallery and not services.CultureMeaning.startupError)
                  assert(services.NetworkBridge.ready and services.Restructuring.ready)
                  assert(services.IndustryHistory.Credit(0).known)
                """)
                if mode == 'factory':
                    self.assertEqual(vm.eval('faults'), 1)
                if mode in ABSENT:
                    self.assertFalse(vm.eval('SPCProbe or SPCPerformance or SPCDiagnosticLog'))
                    self.assertTrue(any(r['module'] == 'Probe.lua' and r['status'] == 'NOT_PACKAGED'
                                        for r in vm.loads))

    def test_player_gate_family_crew_and_route_evidence_survive_joint_removal(self):
        for mode in ('enabled', *ABSENT):
            with self.subTest(mode=mode):
                vm = entry('RuntimeCore', 'enabled', profile=joint(mode))
                self.check_loads(vm)
                vm.execute("""
                  local p=SPCP0
                  local function gate(civ,leader,human,multi,expected)
                   PlayerConfigurations[0]={GetCivilizationTypeName=function()return civ end,
                    GetLeaderTypeName=function()return leader end}
                   Players[0].IsHuman=function()return human end
                   GameConfiguration.IsAnyMultiplayer=function()return multi end
                   local yes,_,state=p.IsTestPlayer(0)
                   assert(yes==(expected=='ELIGIBLE') and state==expected)
                  end
                  local civ,leader='CIVILIZATION_SPC_TEST','LEADER_SPC_TEST'
                  gate(civ,leader,true,false,'ELIGIBLE')
                  gate(civ,'LEADER_SPC_T_ROOSEVELT',true,false,'INELIGIBLE')
                  gate(civ,leader,false,false,'INELIGIBLE')
                  gate(civ,leader,true,true,'INELIGIBLE')
                  gate(civ,leader,nil,false,'UNKNOWN')
                  gate(civ,leader,true,nil,'UNKNOWN')
                  local reads=0
                  GameInfo.DistrictReplaces=function()
                   reads=reads+1;local i=0;local rows={
                    {CivUniqueDistrictType='A',ReplacesDistrictType='B'},
                    {CivUniqueDistrictType='B',ReplacesDistrictType='DISTRICT_THEATER'}}
                   return function()i=i+1;return rows[i]end
                  end
                  assert(p.Family('DISTRICT_CAMPUS')=='RESEARCH' and reads==0)
                  assert(p.Family('A')=='CULTURE' and reads==1)
                  GameInfo.GameSpeeds={GAMESPEED_STANDARD={CostMultiplier=67}}
                  assert(p.CrewBase('UNIT_SPC_CREW_250')==260 and p.CrewAmount('UNIT_SPC_CREW_250')==174)
                  assert(p.RouteUnitRelevant(0,5) and not p.RouteUnitRelevant(0,5,{}))
                  assert(p.RouteUnitRelevant(0,5,{[5]=true}))
                  GameInfo.Units={[1]={MakeTradeRoute=false},[2]={MakeTradeRoute=1}}
                  Players[0].GetUnits=function()return {FindID=function(_,id)
                   return {GetType=function()return id end}end}end
                  assert(not p.RouteUnitRelevant(0,1) and p.RouteUnitRelevant(0,2))
                """)

    def test_ui_callbacks_and_publication_after_joint_removal(self):
        for name in UI_ROOTS:
            if name == 'CrewProjectOrder':
                continue  # All three base paths below.
            expected = None
            for mode in ('enabled', *ABSENT):
                with self.subTest(name=name, mode=mode):
                    vm = ui_root(name, joint(mode))
                    self.check_loads(vm)
                    self.assertIsNone(vm.globals().SPCProbe)
                    if name == 'P0Panel':
                        vm.execute(SELECT_CITY + """
                          Controls.SpecialistsButton.callbacks[1]()
                          Controls.CultureInsightsButton.callbacks[1]()
                        """)
                    actions = [v for _, v in sorted(vm.eval('packets').items())]
                    self.assertEqual(actions, UI_ACTIONS.get(name, []))
                    hooks = vm.eval('Events.LoadScreenClose.Count(),Events.GameCoreEventPublishComplete.Count()')
                    if name == 'Institutions':
                        self.assertEqual(hooks, (0, 0))
                        self.assertEqual(vm.eval('LuaEvents.SPC_InstitutionOverview.Count()'), 1)
                        vm.execute(DETAILS_CLICK)
                    elif name == 'GreatWorksOverview_SPCMeaning':
                        self.assertEqual(hooks, (0, 1))
                        self.assertEqual(vm.eval('Events.GameCoreEventPlaybackComplete.Count()'), 1)
                    else:
                        self.assertGreater(hooks[0], 0)
                    if expected is None:
                        expected = hooks
                    self.assertEqual(hooks, expected)
                    vm.execute('if shutdown then shutdown()end')
                    if name == 'Institutions':
                        self.assertEqual(vm.eval('LuaEvents.SPC_InstitutionOverview.Count()'), 0)
                    if name == 'GreatWorksOverview_SPCMeaning':
                        vm.execute("""
                          assert(nativeShutdowns==1 and Events.GameCoreEventPublishComplete.Count()==0)
                          assert(Events.GameCoreEventPlaybackComplete.Count()==0)
                        """)

    def test_production_wrappers_lose_only_crew_diagnostic_hook(self):
        for base in ('DL_ProductionPanel', 'ProductionPanel', 'ProductionPanel_Babylon_Heroes'):
            for mode, profile in [('enabled', joint('enabled')),
                                  ('crew', stripped('throw', 'CrewCompletionDiagnostics')),
                                  *((m, joint(m)) for m in ABSENT)]:
                with self.subTest(base=base, mode=mode):
                    vm = ui_root('CrewProjectOrder', profile, base)
                    self.check_loads(vm)
                    self.assertEqual(vm.eval('Events.LoadScreenClose.Count()'), 4)
                    self.assertEqual(vm.eval('Events.GameCoreEventPublishComplete.Count()'),
                                     12 if mode == 'enabled' else 11)
                    vm.execute("""
                      assert(GetDataHelper().ProjectItems and #packets==0)
                      shutdown();assert(nativeShutdowns==1)
                    """)

    def test_route_acknowledgement_and_two_worker_changes_with_no_observers(self):
        expected = None
        for mode in ('enabled', *ABSENT):
            with self.subTest(mode=mode):
                profile = joint(mode)
                g, u, packets = route_pair('enabled', profile)
                panel = entry('UI/GPPRefresh', 'enabled', profile=profile)
                sent = gpp(panel)
                for vm in (g, u, panel):
                    self.check_loads(vm)
                if expected is None:
                    expected = (packets, sent)
                self.assertEqual((packets, sent), expected)

    def test_selected_city_buttons_report_with_absent_or_throwing_observers(self):
        expected = None
        for mode in (*PROFILES, 'factory', 'observer', 'sink'):
            with self.subTest(mode=mode):
                profile = joint(mode)
                game = full_game(profile, mode)
                game.execute(MANUAL)
                game.globals().breakLogs = mode == 'sink'
                panel = ui_root('P0Panel', profile)
                packets = connect_panel(game, panel)
                visible = []

                def click(button, action, *, failed=False):
                    index = len(packets)
                    panel.execute('Controls[...].callbacks[1]()', button + 'Button')
                    self.assertEqual(len(packets), index + 1)
                    packet = packets[-1]
                    self.assertEqual(packet['Action'], action)
                    self.assertEqual(game.eval('reports.RequestDepth'), 0)
                    self.assertTrue(panel.eval('frame==nil'))
                    text = panel.eval('Controls.Status.text')
                    visible.append(text)
                    if failed:
                        self.assertIsNone(game.eval('reports.LastToken'))
                        self.assertEqual(game.eval('reports.RequestToken'), packet['Token'])
                        self.assertIn('READ FAILED', text)
                    else:
                        self.assertEqual(game.eval('reports.LastToken'), packet['Token'])
                        self.assertIn(' | ACK | ', text)
                    return text

                workers = click('Specialists', 'SPECIALISTS')
                self.assertIn('DISTRICT_CAMPUS workers=2 complete=true', workers)
                pending = click('CultureInsights', 'CULTURE_INSIGHTS_READ')
                self.assertIn('历史记录：2份　当前有效：1份', pending)
                self.assertIn('CN_NOT_READY', pending)
                game.execute(KNOWN_NETWORK)
                confirmed = click('CultureInsights', 'CULTURE_INSIGHTS_READ')
                self.assertIn('LOC_SPC_INSIGHT_TOURISM_CURRENT', confirmed)
                self.assertIn('本城预期 +4 文化', confirmed)
                self.assertNotIn('MUTATED', pending + confirmed)
                game.execute('assert(workerReads==2 and historyReads==2)')
                if mode == 'enabled':
                    game.execute("""
                      assert(#logs==11 and logs[1]:find('historical=2 effective=1'))
                      assert(logs[2]:find('CIVILIZATION_OTHER') and logs[3]:find('effective=false'))
                      assert(logs[5]:find('NETWORK_WAIT') and logs[6]:find('NETWORK_INPUT'))
                      assert(logs[10]:find('percent=2') and logs[11]:find('expected=4'))
                    """)
                else:
                    self.assertEqual(game.eval('#logs'), 0)
                if mode == 'observer':
                    game.execute('assert(mutatedHistory and mutatedWait and faults>0)')
                if mode == 'sink':
                    game.execute('assert(stageFaults>0 and diagnosticFaults>0)')

                game.execute('failWorkers=true')
                failure = click('Specialists', 'SPECIALISTS', failed=True)
                self.assertIn('NATIVE_WORKER_READ', failure)
                self.assertIn('BEFORE_GetWorkerCount', failure)
                game.execute("""
                  assert(reports.FailureAt=='BEFORE_GetWorkerCount' and reports.Stage:find('NATIVE_WORKER_READ'))
                  assert(#reports.Events<=32 and reports.Events[#reports.Events]:find('NATIVE_WORKER_READ'))
                  failWorkers=false
                """)
                self.assertEqual(click('Specialists', 'SPECIALISTS'), workers)
                game.execute('unknown=true')
                unknown = click('CultureInsights', 'CULTURE_INSIGHTS_READ')
                self.assertIn('UNKNOWN', unknown)
                self.assertNotIn('历史记录：0', unknown)
                game.execute("assert(reports.Stage:find('EXPEDITION_INSIGHTS_ISOLATED'));missing=true")
                self.assertIn('UNKNOWN', click('CultureInsights', 'CULTURE_INSIGHTS_READ'))
                game.execute("""
                  assert(historyReads==3 and #reports.Events<=32)
                  local e=reports.ErrorLog.entries[#reports.ErrorLog.entries]
                  assert(e.label=='CULTURE_INSIGHTS_READ 0:4 CITY_LOOKUP' and e.text=='CITY_LOOKUP')
                """)
                self.assertEqual(len({p['Token'] for p in packets}), 7)
                if expected is None:
                    expected = (packets, visible)
                self.assertEqual((packets, visible), expected)

    def test_insight_exception_is_a_failed_request_even_without_probes(self):
        for mode in ('enabled', *ABSENT, 'observer', 'sink'):
            with self.subTest(mode=mode):
                profile = joint(mode)
                game = full_game(profile, mode)
                game.execute(MANUAL)
                game.globals().breakLogs = mode == 'sink'
                panel = ui_root('P0Panel', profile)
                packets = connect_panel(game, panel)

                def read():
                    panel.execute('Controls.CultureInsightsButton.callbacks[1]()')
                    self.assertEqual(game.eval('reports.RequestDepth'), 0)
                    self.assertTrue(panel.eval('frame==nil'))
                    return panel.eval('Controls.Status.text')

                normal = read()
                self.assertIn('历史记录：2份', normal)
                game.execute("""
                  local store=reports.CityProgressionStore
                  local original=store.ReadExpeditionInsights
                  function store.ReadExpeditionInsights(pid,c)
                   store.ReadExpeditionInsights=original
                   error('INJECTED_HISTORY_DEFECT',0)
                  end
                """)
                failed = read()
                self.assertIn('READ FAILED', failed)
                self.assertIn('INJECTED_HISTORY_DEFECT', failed)
                self.assertNotIn('历史记录：', failed)
                self.assertIsNone(game.eval('reports.LastToken'))
                self.assertEqual(game.eval('reports.RequestToken'), packets[-1]['Token'])
                game.execute("""
                  assert(reports.FailureAt:find('CULTURE_INSIGHTS_READ') and reports.FailureAt:find('0:4'))
                  assert(reports.Stage:find('INJECTED_HISTORY_DEFECT'))
                """)
                self.assertEqual(read(), normal)
                self.assertEqual(game.eval('reports.LastToken'), packets[-1]['Token'])
                game.execute("""
                  assert(not reports.FailureAt and historyReads==2)
                  local found=false
                  for _,line in ipairs(reports.Events)do
                   if line:find('INJECTED_HISTORY_DEFECT')then found=true end
                  end
                  assert(found and #reports.Events<=32)
                """)

    def test_probe_alone_can_disappear_without_replacing_production_or_counter_services(self):
        omitted = [(mode, stripped(mode, 'Probe')) for mode in ABSENT]
        files_only = [(mode, PackageVFS(absent=['Probe'], missing_include=mode,
                                        forbidden_globals=['SPCProbe'])) for mode in ABSENT]
        for mode, profile in [('enabled', PackageVFS()), *omitted, *files_only]:
            with self.subTest(mode=mode, files_only=bool(profile.absent)):
                vm = full_game(profile)
                self.check_loads(vm)
                vm.execute("""
                  local p=SPCP0
                  assert(p.FactReadService==services.EffectiveFacts and SPCPerformance)
                  assert(SPCSelectedCityReports.Specialists and SPCSelectedCityReports.CultureInsights)
                  assert(not p.Encode and not p.CrewPreview and not p.Summary)
                """)
                if mode == 'enabled':
                    vm.execute("""
                      local d=SPCProbe
                      assert(d.Encode({b=1,a=2})=='{a=2,b=1}')
                      local r=d.CrewPreview(260,500,400,'BUILDING')
                      assert(r.applied==100 and r.wasted==160 and r.nextTarget==0)
                      assert(d.Summary(5)=='OUTSIDE_TEST_CIV' and d.CityRoleFacts({}).status=='REJECTED_PLAYER')
                      local _,complete=d.Snapshot('TEST',5,'OUTSIDE')
                      assert(complete==false)
                    """)
                else:
                    self.assertIsNone(vm.globals().SPCProbe)
                vm.execute(MANUAL + """
                  GameEvents.SPC_P0_Request.Fire(0,{Action='SPECIALISTS',CityID=4,Token='selected'})
                  assert(reports.LastToken=='selected' and reports.Snapshot:find('workers=2'))
                  assert(workerReads==1 and historyReads==0 and reports.RequestDepth==0)
                """)

    def test_selected_district_filter_and_existing_read_limits(self):
        for mode in ('enabled', *ABSENT):
            with self.subTest(mode=mode):
                vm = full_game(joint(mode))
                vm.execute(MANUAL + """
                  local rows={}
                  function player:GetDistricts()return {Members=function()return ipairs(rows)end}end
                  local function other(owner,id)
                   local c={GetOwner=function()return owner end,GetID=function()return id end}
                   return {GetCity=function()return c end,GetType=function()error('CROSSED_CITY')end}
                  end
                  local function read()return SPCSelectedCityReports.Specialists(city,function()end)end
                  rows={other(1,4),other(0,5)}
                  assert(read():find('NO_SPECIALTY_DISTRICT') and workerReads==0)
                  for i=1,6 do rows[#rows+1]=dist end
                  assert(select(2,read():gsub('workers=2',''))==6 and workerReads==6)
                  rows[#rows+1]=dist
                  local ok,err=pcall(read)
                  assert(not ok and err:find('DISPLAY_LIMIT') and workerReads==12)
                  for i=1,512 do rows[i]=rows[1]end
                  assert(read():find('NO_SPECIALTY_DISTRICT'))
                  rows[513]=dist
                  ok,err=pcall(read)
                  assert(not ok and err:find('PLAYER_DISTRICT_SCAN_LIMIT') and workerReads==12)
                  assert(historyReads==0)
                """)
