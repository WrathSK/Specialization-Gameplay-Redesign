"""Expedition movement and Sleep costs on production paths, including no observer."""
from unittest import TestCase
from unittest.mock import patch

from lupa.lua51 import LuaRuntime

import test_expedition_gate as native
import test_expedition_spy_gate as spy
import test_expedition_training as training
import test_expedition_spy_activity_ui as activity

PROFILES = ('absent', 'enabled', 'disabled', 'factory_error', 'listener_error')


def arrival(mode, via_entry, failure=None):
    install = '''
      movementListeners=0
      Events.UnitMoveComplete={Add=function(fn)movementListeners=movementListeners+1;onMovement=fn end}
      local d=SPCExpeditionTrainingDiagnostics
      sampleFactory=d.GateSamples
    '''
    if mode == 'absent':
        install = None
    elif mode == 'disabled':
        install += 'd.ENABLED=false'
    elif mode == 'factory_error':
        install += "sampleFactory=function()error('BAD_FACTORY')end"
    elif mode == 'listener_error':
        install += """sampleFactory=function()
          return function()observerErrors=(observerErrors or 0)+1;error('BAD_TRACE')end
        end"""
    with (patch.object(native, 'LuaRuntime', LuaRuntime),
          patch.object(native, 'source', side_effect=AssertionError('retired Gate')),
          patch.object(training, 'gate', lambda: spy.gate(samples=install))):
        vm = training.fixture()
    lines = []
    vm.globals().print = lines.append
    vm.globals().viaEntry = via_entry
    vm.globals().injection = failure
    vm.execute("""
      reserve();born();complete();pulse();confirmName('name',50)
      assert(state().phase=='CREATED' and state().unitID==50 and initCalls==0)
      local p={UnitID=50}
      if viaEntry then
       targetCity.y=9
       entryCity={id=11,owner=3,x=15,y=8}
       for k,v in pairs(targetCity)do if type(v)=='function'then entryCity[k]=v end end
       targetCities.Members=function()local a={targetCity,entryCity};local i=0;return function()i=i+1;if a[i]then return i,a[i]end end end
       PlayersVisibility={[2]={IsRevealed=function(self,x,y)return y~=9 end}}
       p.TargetY=9;p.EntryX=15;p.EntryY=8
      end
      local travel=nativeDispatch('go',p);assert(travel.phase=='TRAVELLING',tostring(travel.error or travel.stop))
      local query=Units.GetUnitsInPlot
      plotReads=0
      Units.GetUnitsInPlot=function(...)plotReads=plotReads+1;return query(...)end
      local u=unit(51,100,2,15,8);u.name=units[50].name;units[50]=nil;units[51]=u
      if injection=='throw'then UnitManager.PlaceUnit=function()placeCalls=placeCalls+1;error('NATIVE_TEST_ERROR',0)end end
      if injection=='noop'then placeNoop=true end
      currentTurn=83;ownTurn(2)
      arrivalReads=plotReads
      reply=req('READ','arrival')
      assert(placeCalls==(viaEntry and 1 or 0) and destroys==0 and insightWrites==0)
    """)
    return vm, lines


def sleep(mode):
    prelude = "print=function()end\n"
    if mode == 'disabled':
        prelude += 'SPCExpeditionTrainingDiagnostics.ENABLED=false'
    elif mode == 'factory_error':
        prelude += "SPCExpeditionTrainingDiagnostics.Open=function()error('BAD_FACTORY')end"
    elif mode == 'listener_error':
        prelude += """
          function badSample()badCalls=(badCalls or 0)+1;error('TRACE_ERROR')end
          SPCExpeditionTrainingDiagnostics.ActivitySample=badSample
          SPCExpeditionTrainingDiagnostics.ActivityDenial=badSample
        """
    with patch.object(activity, 'LuaRuntime', LuaRuntime):
        v = activity.bridge(with_trace=mode!='absent', before_init=prelude)
    v.execute("""
      local can=UnitManager.CanStartOperation
      checks={}
      UnitManager.CanStartOperation=function(u,hash,target,visible,hint)
       if not visible and hint==false then
        checks[#checks+1]=ExposedMembers.SPC_ExpeditionActivity.mode
       end
       return can(u,hash,target,visible,hint)
      end
    """)
    return v


class Sampling(TestCase):
    def test_direct_or_entry_only_the_observer_sweeps_occupants(self):
        for via in (False, True):
            results = set()
            for mode in PROFILES:
                with self.subTest(via=via, mode=mode):
                    v, lines = arrival(mode, via)
                    v.execute("assert(reply.phase=='ARRIVED' and units[51].y==targetCity.y)")
                    results.add(v.execute("return reply.phase,reply.unitID,units[51].x,units[51].y,placeCalls,storeWrites"))
                    enabled = mode == 'enabled'
                    self.assertEqual(v.eval("movementListeners or 0"), int(enabled))
                    self.assertEqual(v.eval("arrivalReads"), 2 if enabled and via else 0)
                    self.assertEqual(v.eval("plotReads-arrivalReads"), int(enabled))
                    self.assertEqual(any('placement=POST' in x for x in lines), enabled and via)
                    if mode == 'listener_error':
                        self.assertGreater(v.eval('observerErrors'), 0)
            self.assertEqual(len(results), 1)

    def test_observer_cannot_authorize_an_inexact_move_or_hide_a_native_error(self):
        for mode in PROFILES:
            for failure, code in (('noop', 'EXACT_PLACEMENT_REJECTED'), ('throw', 'NATIVE_TEST_ERROR')):
                with self.subTest(mode=mode, failure=failure):
                    vm, _ = arrival(mode, True, failure)
                    self.assertEqual(vm.eval('reply.phase'), 'HELD')
                    self.assertEqual(vm.eval('reply.stop'), code)

    def test_two_guards_and_one_sleep_wake_regardless_of_startup_sample(self):
        for mode in PROFILES:
            with self.subTest(mode=mode):
                v = sleep(mode)
                v.execute("""
                  publish('SLEEP')
                  assert(sleepCalls==1 and arms==1 and #packets==1 and packets[1].Result=='ASLEEP' and packets[1].Owned)
                  for i=1,30 do Events.GameCoreEventPublishComplete()end
                  publish('RELEASE',true)
                  assert(sleepCalls==1 and wakeCalls==1 and #packets==2 and packets[2].Result=='RELEASED')
                """)
                expected = 'SLEEP,SLEEP,ARMED' if mode=='enabled' else 'SLEEP,ARMED'
                self.assertEqual(v.eval("table.concat(checks,',')"), expected)
                if mode == 'listener_error':
                    self.assertEqual(v.eval('badCalls'), 1)

    def test_denial_explanation_is_optional_and_cannot_override_permission(self):
        for mode in PROFILES:
            with self.subTest(mode=mode):
                v = sleep(mode)
                v.execute("""
                  OperationResultsTypes={NO_TARGETS=42};UnitOperationResults={FAILURE_REASONS=9}
                  explanationReads=0
                  UnitManager.CanStartOperation=function(u,h,t,visible,hint)
                   if hint==42 then explanationReads=explanationReads+1;return true,{[9]={'LOC_REASON_ONE'}} end
                   return false
                  end
                  publish('SLEEP')
                  assert(sleepCalls==0 and arms==0 and #packets==1 and packets[1].Result=='REJECTED')
                  assert(not packets[1].Owned and packets[1].Detail:find('ACTIVITY_SLEEP_NOT_ALLOWED',1,true))
                """)
                self.assertEqual(v.eval('explanationReads'), int(mode=='enabled'))
                if mode == 'listener_error':
                    self.assertEqual(v.eval('badCalls'), 2)
