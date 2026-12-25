"""Exercise the real runner with small, isolated selections and actual Lupa VMs."""
import contextlib
import io
import json
import sys
import types
import unittest
from unittest.mock import patch

import lupa.lua51
import lupa.lua55
import refactor_harness as harness
import run_refactor as runner
import test_store_write_boundaries as store
from test_refactor_evidence import FixtureRepository


class RuntimeEvidence(FixtureRepository):
    def run_cases(self, methods, *, non_lua=(), stage='CurrentGameplay', selected=None,
                  expected_exit=1, counterexamples=None):
        module = types.ModuleType('vm_probe')
        module.Probe = type('Probe', (unittest.TestCase,), {'__module__': module.__name__, **methods})
        prefix = 'vm_probe.Probe.'
        selection = {
            'stages': {stage: [prefix + n for n in (methods if selected is None else selected)]},
            'current_non_lua': [prefix + n for n in non_lua],
            'counterexamples': counterexamples or {}, 'external_prerequisites': [],
            'exclusions': [], 'native_mocks': [],
        }
        tests = self.root / 'DevelopmentTests'
        (tests / 'refactor_selection.json').write_text(json.dumps(selection))
        output = self.root / 'local/refactor' / stage / 'closure.json'
        argv = ['run_refactor.py', '--stage', stage, '--output', str(output)]
        def constructors():
            return (lupa.LuaRuntime, lupa.lua51.LuaRuntime, lupa.lua55.LuaRuntime,
                    harness.NativeLua51, store.LuaRuntime)
        original = constructors()
        with (patch.dict(sys.modules, {module.__name__: module}),
              patch.dict(harness.RUN, {'executed': {}, 'contexts': []}, clear=True),
              patch.object(runner, 'ROOT', self.root),
              patch.object(runner, '__file__', str(tests / 'run_refactor.py')),
              patch.object(runner, 'external_identity', return_value={}),
              patch('refactor_static.check', return_value={'widened': []}),
              patch.object(sys, 'argv', argv), contextlib.redirect_stdout(io.StringIO()),
              contextlib.redirect_stderr(io.StringIO())):
            code = runner.main()
        self.assertEqual(constructors(), original)
        report = json.loads(output.read_text())
        self.assertEqual(code, expected_exit, report['failure_details'])
        self.assertEqual(report['backend'], report['environment']['backend'])
        if expected_exit:
            self.assertEqual(report['status'], 'FAIL')
        return report

    def test_context_imported_factory_and_shared_fixture_count_once_each(self):
        def current(case):
            from lupa.lua51 import LuaRuntime
            harness.Context()
            LuaRuntime()
            store.LuaRuntime()
        r = self.run_cases({'test_vm': current, 'test_static': lambda case: None},
                           non_lua=['test_static'], expected_exit=0)
        self.assertEqual(r['status'], 'LOCAL_SIMULATION_PASS')
        self.assertEqual(r['lua_versions_by_test'], {
            'vm_probe.Probe.test_vm': ['Lua 5.1'] * 3, 'vm_probe.Probe.test_static': []})
        self.assertEqual(r['environment']['lua_instances'], {'Lua 5.1': 3})

    def test_mixed_and_caught_wrong_backend_are_still_failures(self):
        def mixed(case):
            harness.NativeLua51()
            with case.assertRaisesRegex(RuntimeError, 'Lua 5.5'):
                lupa.lua55.LuaRuntime()
        r = self.run_cases({'test_mixed': mixed})
        self.assertEqual(r['environment']['lua_instances'], {'Lua 5.1': 1, 'Lua 5.5': 1})
        self.assertEqual(r['unexpected'][0]['reason'], 'unexpected Lua version')

    def test_default_backend_fails_at_construction_with_its_version(self):
        def wrong(case):
            lupa.LuaRuntime()
            case.fail('reached fixture body')
        r = self.run_cases({'test_wrong': wrong})
        self.assertEqual(r['backend'], 'Lua 5.5')
        self.assertIn('created Lua 5.5', r['failure_details']['vm_probe.Probe.test_wrong'])

    def test_non_lua_list_cannot_cover_a_missing_or_misclassified_execution(self):
        def executed(case):
            harness.NativeLua51()
        r = self.run_cases({'test_none': lambda case: None, 'test_static': executed},
                           non_lua=['test_static', 'test_nonexistent'])
        self.assertEqual(len(r['unexpected']), 3)
        self.assertIn('required Lua instance missing', {e['reason'] for e in r['unexpected']})

    def test_skips_duplicate_selection_and_missing_name_cannot_pass(self):
        def skipped(case):
            harness.NativeLua51()
            case.skipTest('fixture skip')
        def ok(case):
            harness.NativeLua51()
        r = self.run_cases({'test_skip': skipped, 'test_ok': ok},
                           selected=['test_skip', 'test_ok', 'test_ok', 'test_absent'])
        self.assertEqual(r['skipped'], [{'test': 'vm_probe.Probe.test_skip', 'reason': 'fixture skip'}])
        self.assertTrue(r['errors'])
        self.assertTrue(any('unique' in e['reason'] for e in r['unexpected']))
        self.assertTrue(any('vm_probe.Probe.test_skip' in e.get('missing_passes', []) for e in r['unexpected']))

    def test_discovery_exception_keeps_cause_and_restores_constructors(self):
        def discover(*args):
            harness.NativeLua51()
            raise RuntimeError('original discovery fault')
        with patch.object(unittest.TestLoader, 'loadTestsFromNames', discover):
            r = self.run_cases({'test_case': lambda case: None})
        self.assertEqual(r['lua_versions_by_test'], {'<outside test>': ['Lua 5.1']})
        self.assertIn('original discovery fault', r['failure_details']['runner:discovery'])

    def test_history_reports_its_real_backend_without_redirection(self):
        def historical(case):
            case.assertEqual(lupa.lua55.LuaRuntime().eval('_VERSION'), 'Lua 5.5')
        r = self.run_cases({'test_old': historical}, stage='Historical', expected_exit=0)
        self.assertEqual(r['backend'], 'Lua 5.5')

    def baseline(self, *, failure='KNOWN', skip=False, omit=False, current=False, expected_exit=1):
        def control(case):
            harness.NativeLua51()
            if skip:
                case.skipTest('control skipped')
        def property_case(case):
            harness.NativeLua51()
            if failure:
                case.assertTrue(False, failure)
        stage = 'NetworkReceptionCapital'
        expected = {'vm_probe.Probe.test_property': {'owner_stage': stage, 'code': 'KNOWN'}}
        return self.run_cases({'test_control': control, 'test_property': property_case},
                              selected=['test_control'] if omit else None,
                              stage='CurrentGameplay' if current else stage,
                              expected_exit=expected_exit, counterexamples=expected)

    def test_exact_baseline_is_open_and_counts_only_passing_controls(self):
        r = self.baseline(expected_exit=0)
        self.assertEqual(r['status'], 'BASELINE_RECORDED_WITH_OPEN_GATES')
        self.assertEqual(r['passing_properties'], ['vm_probe.Probe.test_control'])
        self.assertEqual([x['code'] for x in r['counterexamples']], ['KNOWN'])

    def test_retired_baseline_counts_as_a_normal_pass(self):
        def active(case):
            case.assertEqual(harness.NativeLua51().eval('_VERSION'), 'Lua 5.1')

        r = self.run_cases({'test_case': active}, stage='NetworkReceptionCapital', expected_exit=0)
        self.assertEqual(r['status'], 'LOCAL_SIMULATION_PASS')
        self.assertEqual(r['counterexamples'], [])

    def test_retired_baseline_still_requires_lua_evidence(self):
        r = self.run_cases({'test_case': lambda case: None}, stage='NetworkReceptionCapital')
        self.assertTrue(any('instance missing' in e['reason'] for e in r['unexpected']))

    def test_capital_isolation_requires_a_real_lua_51_execution(self):
        r = self.run_cases({'test_case': lambda case: None}, stage='CapitalIsolation')
        self.assertTrue(any('instance missing' in e['reason'] for e in r['unexpected']))

    def test_shared_diagnostics_requires_a_real_lua_51_execution(self):
        r = self.run_cases({'test_case': lambda case: None}, stage='SharedDiagnostics')
        self.assertTrue(any('instance missing' in e['reason'] for e in r['unexpected']))

    def test_baseline_rejects_a_different_failure(self):
        r = self.baseline(failure='UNRELATED')
        self.assertEqual(r['counterexamples'], [])
        self.assertEqual(r['failures'], ['vm_probe.Probe.test_property'])

    def test_baseline_rejects_an_omitted_counterexample(self):
        r = self.baseline(omit=True)
        self.assertTrue(any('registered' in e['reason'] for e in r['unexpected']))

    def test_baseline_rejects_a_skipped_control(self):
        r = self.baseline(skip=True)
        self.assertEqual(r['skipped'][0]['test'], 'vm_probe.Probe.test_control')
        self.assertEqual(len(r['counterexamples']), 1)

    def test_passing_property_requires_explicit_retirement(self):
        r = self.baseline(failure=None)
        self.assertTrue(any('retire' in e['reason'] for e in r['unexpected']))

    def test_confirmed_counterexample_does_not_satisfy_current_gameplay(self):
        r = self.baseline(current=True)
        self.assertEqual(len(r['counterexamples']), 1)
        self.assertTrue(r['unexpected'])


if __name__ == '__main__':
    unittest.main()
