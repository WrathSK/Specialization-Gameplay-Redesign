"""B576 (B566 Advisor S4/S5/S7): retired probe and outgoing-only residue, capacity
listeners under the startup guard, and first causes kept for fact delivery and
Expedition mission reads. Native behaviour is not claimed.
"""
import re
import unittest

from refactor_harness import Context, ROOT
import test_pu03_delivery as delivery

M = ROOT / 'Mod'


def error_log(lua):
    return lua.eval("(function()local out={};for _,e in ipairs((shared.ErrorLog or {entries={}}).entries)do out[#out+1]=e.label..'|'..e.text end;return table.concat(out,'\\n')end)()")


class Residue(unittest.TestCase):
    def test_movement_probe_lock_methods_and_layout_are_gone(self):
        gate = (M / 'ExpeditionSpyGate.lua').read_text()
        self.assertNotRegex(gate, r'(?i)movementProbe')
        self.assertFalse((M / 'UI' / 'ExpeditionMovementProbe.xml').exists())
        self.assertNotIn('ExpeditionMovementProbe', (M / 'SpecializationP0.modinfo').read_text())

    def test_outgoing_only_projection_is_gone(self):
        bridge = (M / 'NetworkBridge.lua').read_text()
        self.assertNotIn('CurrentOutgoingDomestic', bridge)
        self.assertNotIn('directOutgoing', bridge)
        live = [p.name for p in M.rglob('*.lua') if 'CurrentOutgoingDomestic' in p.read_text()]
        self.assertEqual(live, [])


class CapacityStartup(unittest.TestCase):
    def make(self):
        c = Context()
        c.load('SafeCallbacks');c.load('NativeFacts');c.load('RuntimeComposition')
        c.execute("print=function()end;local P={IsTestPlayer=function()return true end,Field=function(o,k)return o and o[k]end};shared.NativeFacts=SPCNativeFacts.New(P,shared);d=SPCRuntimeComposition.New(shared);calls={}")
        return c

    def test_listener_of_a_failed_start_never_runs(self):
        c = self.make()
        c.execute("""
        assert(not d.Run('Broken',{}, {},function()
         shared.NativeFacts.OnCapacity(function()calls.broken=(calls.broken or 0)+1 end)
         error('INJECTED_AFTER_SUBSCRIPTION')
        end))
        assert(d.Run('Healthy',{}, {},function()shared.NativeFacts.OnCapacity(function()calls.healthy=(calls.healthy or 0)+1 end)end))
        shared.NativeFacts.Capacity(0,{1})
        assert(calls.broken==nil and calls.healthy==1)
        assert(shared.StartStatus.Broken.state=='FAILED')
        """)
        self.assertIn('NativeFacts:CAPACITY_LISTENER|', error_log(c))
        self.assertIn('STARTUP_FAILED_Broken', error_log(c))

    def test_first_listener_cause_survives_a_later_one(self):
        c = self.make()
        c.execute("""
        assert(d.Run('A',{}, {},function()shared.NativeFacts.OnCapacity(function()error('FIRST_LISTENER_CAUSE')end)end))
        assert(d.Run('B',{}, {},function()shared.NativeFacts.OnCapacity(function()error('SECOND_LISTENER_CAUSE')end)end))
        shared.NativeFacts.Capacity(0,{1})
        assert(shared.NativeFacts.errors.CAPACITY_LISTENER:find('SECOND_LISTENER_CAUSE'))
        """)
        log = error_log(c)
        self.assertIn('FIRST_LISTENER_CAUSE', log)
        self.assertIn('SECOND_LISTENER_CAUSE', log)


class FirstCause(unittest.TestCase):
    def test_failed_delivery_cause_stays_after_a_later_success(self):
        c = delivery.registry()
        c.load('SafeCallbacks')
        c.execute("""
        ready=false;fc.RegisterConsumer('Owner',function(e)if not ready then error('ORIGINAL_OWNER_FAULT')end;return receipt(e)end,{kinds={'NETWORK'},delivery='RESPONSIBILITY'})
        emit(1);fc.Flush();assert(fc.retained==1)
        ready=true;wake('Owner','READY',1);fc.Flush();assert(fc.retained==0)
        """)
        self.assertIn('FactDelivery:Owner|', error_log(c))
        self.assertIn('ORIGINAL_OWNER_FAULT', error_log(c))

    def test_mission_reader_keeps_first_internal_error_only(self):
        src = (M / 'ExpeditionSpyRead.lua').read_text()
        self.assertEqual(len(re.findall(r'uncertain=true', src)), 1)
        self.assertIn("not text:match('MISSION_[A-Z_]+')", src)
        gate = (M / 'ExpeditionSpyGate.lua').read_text()
        self.assertIn("SPCSafeCallbacks.Record(shared,'ExpeditionMission:read',value)", gate)
        self.assertIn("SPCSafeCallbacks.Record(shared,'ExpeditionMission:works',sample.firstError)", gate)


if __name__ == '__main__':
    unittest.main()
