"""Production entry points and removable observers. Faults here are injected, not native evidence."""

from collections import deque
from unittest.mock import patch
from xml.etree import ElementTree as ET
import unittest

from refactor_harness import Context, PackageVFS, ROOT
from test_o7_runtime_gc import GC_NATIVE, NORMAL
from test_pu11_package_absence import NATIVE, mirror_bridge, scalars
from test_shared_diagnostics import credit_setup, service


ABSENT = ('throw', 'silent_nil')
PROFILES = ('enabled', 'disabled', *ABSENT)
GLOBALS = {'PerformanceCounters': 'SPCPerformance', 'DiagnosticLog': 'SPCDiagnosticLog'}


def stripped(mode, *modules):
    """Remove both manifest entries. No shim, production source edit or preloaded observer."""
    if mode not in ABSENT:
        return PackageVFS()
    xml = ET.parse(ROOT / 'Mod/SpecializationP0.modinfo')
    for part in ('./Files', './InGameActions/ImportFiles'):
        parent = xml.find(part)
        for module in modules:
            entry, = [e for e in parent.findall('File') if e.text == module + '.lua']
            parent.remove(entry)
    with patch('pathlib.Path.read_bytes', return_value=ET.tostring(xml.getroot())):
        profile = PackageVFS(missing_include=mode, forbidden_globals=[
            GLOBALS.get(name, 'SPC' + name) for name in modules])
    assert not {n + '.lua' for n in modules} & (profile.files | profile.imports)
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
        for mode in (*PROFILES, 'building_check', 'building_create', 'building_remove', 'property_write'):
            with self.subTest(mode=mode):
                ctx = entry('Gameplay', mode)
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
          include('Probe')
          P.SetProperty=SPCP0.SetProperty
          SPCP0.FactReadService=shared.EffectiveFacts
          H.wonder(c,1);H.wonder(c,1);H.wonder(c,3)
          assert(faults==1 and H.historyWrites==3);checkHistory()
          H.reload();checkHistory();assert(H.historyWrites==3)
        """)

    def test_gc_uses_transport_guard_and_own_budget(self):
        expected = None
        for mode in (*PROFILES, 'new', 'prepare', 'record', 'attach'):
            with self.subTest(mode=mode):
                ctx = entry('Gameplay', mode, setup=GC_NATIVE)
                ctx.execute(NORMAL)
                outcomes = scalars(ctx.eval('outcomes'))
                if expected is None:
                    expected = outcomes
                self.assertEqual(outcomes, expected)
                if mode not in PROFILES:
                    self.assertEqual(ctx.eval('faults'), 1)
