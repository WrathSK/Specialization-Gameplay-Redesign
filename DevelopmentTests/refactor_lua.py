"""Observe each VM at construction, before the fixture can alter its globals."""
from collections import Counter
from contextlib import ExitStack, contextmanager
from importlib import import_module
from pkgutil import iter_modules
import re
from unittest.mock import patch


@contextmanager
def record_lua(lupa, harness, report, strict):
    by_test = report['lua_versions_by_test']

    def observe(make):
        def create(*args, **kwargs):
            vm = make(*args, **kwargs)
            version = vm.eval('_VERSION')
            owner = harness.RUN.get('active_test') or '<outside test>'
            by_test.setdefault(owner, []).append(version)
            if strict and version != 'Lua 5.1':
                raise RuntimeError(f'{owner} created {version}, expected Lua 5.1')
            return vm
        return create

    with ExitStack() as stack:
        # Resolve the lazy default before instrumenting its underlying module.
        # Observe other installed engines without redirecting them to 5.1.
        stack.enter_context(patch.object(lupa, 'LuaRuntime', observe(lupa.LuaRuntime)))
        for spec in iter_modules(lupa.__path__):
            if spec.name != 'lua51' and re.fullmatch(r'lua(?:jit)?[0-9]+', spec.name):
                module = import_module('lupa.' + spec.name)
                stack.enter_context(patch.object(module, 'LuaRuntime', observe(module.LuaRuntime)))
        # Both Context and TrackedLua51 delegate to this same constructor.
        stack.enter_context(patch.object(harness, 'NativeLua51', observe(harness.NativeLua51)))
        stack.enter_context(patch.object(lupa.lua51, 'LuaRuntime', harness.TrackedLua51))
        yield


@contextmanager
def current_fixtures(lua51):
    # Only these shared fixture constructors use a different engine in history.
    # Keep their raw VM semantics (no extra includes from TrackedLua51).
    with ExitStack() as stack:
        for name in ('test_b261_commerce', 'test_contract_cleanup_b573',
                     'test_culture_institutions', 'test_expedition_gate', 'test_network_hold_overdue',
                     'test_store_write_boundaries', 'test_shared_d_fact_read'):
            stack.enter_context(patch.object(import_module(name), 'LuaRuntime', lua51))
        yield


def summarize_lua(by_test):
    counts = Counter(v for versions in by_test.values() for v in versions)
    return ', '.join(sorted(counts)) or 'NO_LUA_OBSERVED', dict(counts)


def check_lua(report, names, non_lua):
    """Enforce both directions, including wrong versions caught inside a fixture."""
    unexpected = report['unexpected']
    if len(set(non_lua)) != len(non_lua) or not set(non_lua) <= set(names):
        unexpected.append({'reason': 'non-Lua declarations must be unique selected tests'})
    for name, versions in report['lua_versions_by_test'].items():
        if name not in names or (versions and name in non_lua):
            unexpected.append({'test': name, 'reason': 'unexpected Lua execution or test'})
        elif any(version != 'Lua 5.1' for version in versions):
            unexpected.append({'test': name, 'reason': 'unexpected Lua version', 'versions': versions})
    for name in sorted(set(names) - set(non_lua)):
        if not report['lua_versions_by_test'].get(name):
            unexpected.append({'test': name, 'reason': 'required Lua instance missing'})
