"""Run inside one isolated, physical Mod tree prepared by tools.build_release_candidate."""
from collections import deque
from contextlib import closing
from functools import partial
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

from lupa.lua51 import LuaRuntime
import refactor_harness as harness
from refactor_lua import current_fixtures
import test_b236_crews as crews
import test_b239_commerce as commerce
import test_culture_network as culture
import test_current_localization as localization
import test_environment_assembly as assembly
import test_expedition_spy_task as task
import test_refactor_s6f as investment
import test_release_sampling as samples
import test_research_manuscript as manuscript
import test_runtime_isolation as rt


MOD = harness.ROOT / 'Mod'
XML = ET.parse(MOD / 'SpecializationP0.modinfo')
MODULES = {n + '.lua' for n in rt.OBSERVERS}
PANEL = {'P0Panel', 'UnitSites'}
REMOVED_UI = PANEL | set(rt.DEDICATED)
BANNERS = ('UI/CityBannerManager_SPC_Levels', 'UI/CityBannerManager_SPC_TimedProject')
CASES = (
    'test_network_details', 'test_network_reception_b580', 'test_expedition_training',
    'test_expedition_training_source_loss', 'test_expedition_spy_actions_ui',
    'test_expedition_archive', 'test_capital_settlement', 'test_current_localization',
    'test_environment_assembly.Assembly.test_official_selected_full_gameplay_sql_without_hd',
    'test_environment_assembly.Assembly.test_hd_reconstructed_slice_preserves_exact_loaded_outputs',
    'test_environment_assembly.Assembly.test_spy_grant_candidates',
    'test_release_actions', 'test_release_feedback', 'test_culture_network.Projection',
    'test_meaning_by_work', 'test_management_capacity.Recapture',
    'test_management_capacity_preview.CapacityWindow',
    'test_fact_delivery_resolution.CultureProof',
    'test_fact_delivery_resolution.CultureCityResults',
    'test_fact_delivery_resolution.StartupDelivery.test_no_listener_and_throwing_listener_do_not_change_results',
    'test_fact_delivery_resolution.GlobalDelivery.test_production_keeps_first_cause_and_same_work_without_a_listener',
    'test_fact_delivery_resolution.GlobalDelivery.test_only_the_first_specific_reason_owns_a_global_slot',
    'test_fact_delivery_resolution.GlobalDelivery.test_global_refusal_keeps_the_gate_reason_through_each_audit_wrapper',
    'test_fact_delivery_resolution.GlobalDelivery.test_global_visit_refusal_preserves_a_real_city_cause',
    'test_refactor_s8c5c.Production.test_Dialogue_exit_is_independent_of_transport_startup',
    'test_refactor_s8c5c.Production.test_Dialogue_readback_still_gates_exit_after_a_new_city_id',
    'test_refactor_s8c5c.Production.test_Dialogue_return_reset_is_still_registered_and_history_unchanged',
    'test_research_manuscript.Breakthrough.test_single_candidate_completes_and_spends_prepared',
    'test_research_manuscript.Breakthrough.test_several_candidates_draw_one_in_index_order',
    'test_research_manuscript.Breakthrough.test_fifo_and_chain_one_per_completion',
)


# Cross-profile coverage follows the maintained selection, never discovery of historical stages.
PRODUCTION_MODULES = """
    network_section_b578 current_cold_effects investment_destruction expedition_destruction
    crew_cancel_receipts expedition_returned_source network_effect_fact_receipts
    network_research_receipts network_commerce_contracts reception_capital
    city_peaceful_acquisition city_ownership_cases returned_city_exits network_city_registration
    research_guidance_unknown_source commerce_held_increase investment_network_notice
    network_content fact_delivery_capacity investment_fact_responsibility
    network_effect_write_boundary qualification_loss_ordering
""".split()


def gameplay_cases():
    selection = json.loads((harness.ROOT / 'DevelopmentTests/refactor_selection.json').read_text())
    selected = selection['stages']['CurrentGameplay']
    # This trace assertion is exercised on develop only. It installs the removed collector.
    capture = 'test_expedition_returned_source.ReturnedSource.test_sync_rejection_records_the_reason_code'
    assert capture in selected
    modules = {'test_' + n for n in PRODUCTION_MODULES}
    cases = [x for x in selected if x.split('.')[0] in modules and x != capture]
    assert {x.split('.')[0] for x in cases} == modules
    return cases


def ids(suite):
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            yield from ids(test)
        else:
            yield test.id()


def production_tests():
    # Some retained fixtures import the constructor by value. Configure each captured
    # constructor explicitly. No stub file or replacement logger is installed.
    network = partial(culture.fixture, observers=None)
    with (patch.object(culture, 'fixture', network), patch.object(commerce, 'network_fixture', network),
          patch.object(crews, 'runtime', partial(crews.runtime, observers=False)),
          patch.object(manuscript, 'runtime', partial(manuscript.runtime, observers=False)),
          patch.object(investment, 'development_fixture', partial(investment.development_fixture, observers=False)),
          patch.object(culture, 'LuaRuntime', LuaRuntime),
          patch.object(task, 'LuaRuntime', LuaRuntime), current_fixtures(LuaRuntime)):
        suite = unittest.defaultTestLoader.loadTestsFromNames((*CASES, *gameplay_cases()))
        names = sorted(ids(suite))
        assert names and len(names) == len(set(names))
        result = unittest.TextTestRunner().run(suite)
        assert result.wasSuccessful() and not result.skipped and result.testsRun == len(names)
    return names


def inventory(reduced):
    lua = LuaRuntime()
    assert lua.eval('_VERSION') == 'Lua 5.1'
    files = {p.relative_to(MOD).as_posix() for p in MOD.rglob('*') if p.is_file()}
    omitted = MODULES | {f'UI/{n}.{e}' for n in REMOVED_UI for e in ('xml', 'lua')} | {
        'UI/TimedProjectRead.lua', 'GPPReadout.lua', 'InspirationReadout.lua',
        'ExpeditionGateRead.lua', 'UI/ExpeditionGateWindow.xml',
    }
    assert len(omitted) == 27
    assert files & omitted == (set() if reduced else omitted)
    assert files >= {'UI/ExpeditionSpyWindow.lua', 'UI/ExpeditionSpyWindow.xml', 'RuntimeGC.lua',
                     'SelectedCityReports.lua', 'LegacyCleanup.lua', 'LegacyCleanupCatalog.lua',
                     'Data/CultureMeaningProbe.sql', 'Data/CultureMeaningYields.sql',
                     'UI/GreatWorksOverview_SPCMeaning.lua', 'Data/TestAmerica.sql', 'Text/TestText.sql'}
    for p in MOD.rglob('*.xml'):
        ET.parse(p)
    for p in MOD.rglob('*.lua'):
        lua.execute('local src,name=...;assert(loadstring(src,name))',
                    p.read_text(encoding='utf-8-sig'), p.name)
    return dict(files=len(files), lua=len(list(MOD.rglob('*.lua'))), xml=len(list(MOD.rglob('*.xml'))))


def data():
    # Check object definitions for exact withdrawal and the city additions independently.
    lua = LuaRuntime()
    lua.execute((MOD / 'CultureMeaningModel.lua').read_text())
    model = lua.globals().SPCCultureMeaningModel
    retired = set(model.Retired.values())
    live = set(model.Live.values())
    assert len(retired) == 92 and len(live) == 101 and not live & retired
    assert len(model.Owned) == 193 and set(model.Owned.values()) == retired | live
    assert len(model.Domains) == 9 and len(model.WriteYields) == 6
    # Keep the original 55 final-value definitions under test after retiring the writer.
    previous = {f'BUILDING_SPC_MEANING_PROBE_{kind}_VALUE_{n}'
                for kind, top in dict(SCIENCE=5, PRODUCTION=10, GOLD=30, FOOD=5, FAITH=5).items()
                for n in range(1, top + 1)}
    assert len(previous) == 55 and previous < retired
    sql = {}
    for hd, key in ((False, 'SPC_OFFICIAL_DB'), (True, 'SPC_HD_DB')):
        with closing(assembly.snapshot(key)) as db:
            if hd:
                assembly.strip_replayed_outputs(db, assembly.scoped_outputs(db))
                db.execute('DROP TABLE HD_BuildingTiers')
            files = assembly.replay(db, hd, assembly.ASSEMBLY_ACTIONS | {'SPC_MeaningYields'} if hd else None)
            assert len(files) == (13 if hd else 55)
            condition = " WHERE BuildingType GLOB 'BUILDING_SPC_MEANING_PROBE_*'"
            assert retired == {n for n, in db.execute('SELECT BuildingType FROM Buildings' + condition)}
            pairs = assembly.rows(db, 'SELECT BuildingType,ModifierId FROM BuildingModifiers' + condition)
            kinds = ('WRITING', 'MUSIC', 'SCULPTURE', 'PORTRAIT', 'LANDSCAPE', 'RELIGIOUS', 'ARTIFACT')
            assert sorted(pairs) == sorted((n, n.removeprefix('BUILDING_')+'_'+k) for n in retired for k in kinds)
            selected = sorted((n, m) for n, m in pairs if n in previous)
            assert len(selected) == 385 and all(sum(b == n for b, _ in selected) == 7 for n in previous)
            current = sorted(assembly.rows(db, "SELECT BuildingType,ModifierId FROM BuildingModifiers WHERE BuildingType GLOB 'BUILDING_SPC_MEANING_CITY_*'"))
            assert current == sorted((name, name) for name in live)
            assert len(assembly.rows(db, "SELECT BuildingType FROM Buildings WHERE BuildingType GLOB 'BUILDING_SPC_INSPIRE_PROBE_*'")) == 4
            assert len(assembly.rows(db, "SELECT UnitType FROM Units WHERE UnitType GLOB 'UNIT_SPC_EXPEDITION*'")) == 3
            sql[key] = dict(inputs=files, db=assembly.DB_SHA256[key], legacy_meaning_links=len(selected),
                            meaning_links=len(current), links_sha256=sha256(json.dumps([sorted(pairs), current]).encode()).hexdigest())
    text = {}
    for actions in ('InGameActions', 'FrontEndActions'):
        rows = localization.localized_rows(XML, actions)
        assert rows['en_US'].keys() == rows['zh_Hans_CN'].keys()
        text[actions] = dict(keys=len(rows['en_US']), sha256=sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest())
    return dict(sql=sql, text=text)


def startup(profile):
    game = rt.full_game(profile)
    rt.ProductionSeparation().check_loads(game)
    states = {name: row.state for name, row in game.eval('services.StartStatus').items()}
    assert len(states) == 63 and set(states.values()) == {'OK'}, states
    game.execute("""
      assert(SPCP0.FactReadService==services.EffectiveFacts)
      Events.LoadScreenClose.Fire();publish();Events.PlayerTurnActivated.Fire(0);publish()
      assert(services.NetworkBridge.ready and services.Restructuring.ready)
      assert(services.IndustryHistory.Credit(0).known)
    """)
    return states


def check_failure(profile):
    # Startup alone misses the first manual report. Inject a single store fault, then read again.
    vm = rt.full_game(profile)
    vm.execute(rt.MANUAL)
    vm.execute("""
      local function read(token)
       GameEvents.SPC_P0_Request.Fire(0,{Action='CULTURE_INSIGHTS_READ',Token=token,CityID=4})
       assert(reports.RequestDepth==0)
      end
      read('good1');assert(reports.LastToken=='good1')
      local store=services.CityProgressionStore
      local original=store.ReadExpeditionInsights
      function store.ReadExpeditionInsights(pid,c)
       store.ReadExpeditionInsights=original
       error('INJECTED_HISTORY_DEFECT',0)
      end
      read('fault');assert(reports.LastToken==nil and reports.RequestToken=='fault')
      assert(reports.FailureAt:find('CULTURE_INSIGHTS_READ') and reports.FailureAt:find('0:4'))
      assert(reports.Stage:find('INJECTED_HISTORY_DEFECT'))
      read('good2');assert(reports.LastToken=='good2')
      local e={}
      for i=1,34 do SPCSafeCallbacks.Record(e,'example:'..i,'first failure') end
      SPCSafeCallbacks.Record(e,'example:34','first failure')
      local items=e.ErrorLog.entries
      assert(#items==32 and items[1].seq==3 and items[32].seq==34 and items[32].count==2)
      SPCSafeCallbacks.Record(e,'long',string.rep('x',401));assert(#items[32].text==400)
    """)
    vm.execute("""
      local text,_,result=services.UnitActions.Run(0,{Action='UNIT_ACTION_SPAWN',Token='TEST',CityID=4})
      assert(result.status=='REJECTED' and text:find('CREW_PAID_FORMATION_REQUIRED'))
    """)
    return vm.eval('reports.LastToken,reports.RequestDepth')


def standard_ui(profile, reduced):
    result = {}
    for name in rt.UI_ROOTS:
        if name in PANEL or name == 'CrewProjectOrder':
            continue
        vm = rt.ui_root(name, profile)
        rt.ProductionSeparation().check_loads(vm)
        actions = [v for _, v in sorted(vm.eval('packets').items())]
        assert actions == rt.UI_ACTIONS.get(name, []), (name, actions)
        if name == 'Institutions':
            assert vm.eval('LuaEvents.SPC_InstitutionOverview.Count()') == 1
            vm.execute(rt.DETAILS_CLICK)
        result['UI/' + name] = actions
        vm.execute('if shutdown then shutdown()end')
        if name == 'Institutions':
            assert vm.eval('LuaEvents.SPC_InstitutionOverview.Count()') == 0
    for base in ('ProductionPanel', 'ProductionPanel_Babylon_Heroes', 'DL_ProductionPanel'):
        vm = rt.ui_root('CrewProjectOrder', profile, base)
        rt.ProductionSeparation().check_loads(vm)
        assert vm.eval('Events.GameCoreEventPublishComplete.Count()') == (11 if reduced else 12)
        vm.execute('assert(GetDataHelper().ProjectItems and #packets==0);shutdown();assert(nativeShutdowns==1)')
        script = 'CrewProjectOrder' if base == 'DL_ProductionPanel' else 'SPCProductionPanelOfficial'
        result.setdefault('UI/' + script, []).append(base)
    return result


HOST = {'DL_CityPanelOverview', 'CityPanelOverview_Expansion2', 'DL_CityPanel', 'CityPanel_Expansion2',
        'DL_UnitPanel', 'UnitPanel_Expansion2', 'EspionageChooser_Expansion1', 'EspionagePopup'}


def host_ui(profile, name):
    vm = harness.Context(name, vfs=profile)
    vm.loads = deque(maxlen=512)
    vm.execute(rt.NATIVE + rt.UI_SHAPE + """
       local function base() baseCalls=(baseCalls or 0)+1 end
       CityBanner={UpdateProduction=base,UpdateName=base,Uninitialize=base}
       ViewPanelBreakdown=base;OnShowOverviewPanel=base;Close=base;ViewMain=base
       OnUnitSelectionChanged=base;OnShowMissionAbort=base;OnShowMissionBriefing=base
       OnGameDebugReturn=base;Open=base;ShowMissionCompletedPopup=base
       GetUnitActionsTable=function()return {}end;AddActionToTable=base;OnUnitActionClicked=base
       function UI.RequestPlayerOperation()error('UNEXPECTED_UI_SEND',0)end
    """)
    include = vm.globals().include
    native_bases = []

    def load(dep):
        if dep in HOST:
            native_bases.append(dep)
            return
        if 'UI/' + dep + '.lua' in profile.files and dep + '.lua' not in profile.files:
            dep = 'UI/' + dep
        return include(dep)

    vm.globals().include = load
    vm.load(name)
    assert not vm.load_counts['failed']
    assert all(r['status'] == 'COMPLETED' or r['module'] in MODULES for r in vm.loads)
    if name == 'UI/LevelBanners':
        vm.execute("""init();Events.LoadScreenClose.Fire();publish()
           assert(LuaEvents.SPC_LevelBannerAttach.Count()==1 and LuaEvents.SPC_ClaimIconDecorate.Count()==1)
           shutdown();assert(LuaEvents.SPC_LevelBannerAttach.Count()==0 and LuaEvents.SPC_ClaimIconDecorate.Count()==0)""")
    elif 'Overview' in name:
        vm.execute("""assert(LuaEvents.SPC_PresentationChanged.Count()==1)
            LuaEvents.SPC_PresentationChanged();shutdown();assert(LuaEvents.SPC_PresentationChanged.Count()==0)""")
    elif 'SPCCityPanel' in name:
        vm.execute("""assert(LuaEvents.SPC_TimedProjectDisplayChanged.Count()==1)
            LuaEvents.SPC_TimedProjectDisplayChanged(0,4);shutdown();assert(LuaEvents.SPC_TimedProjectDisplayChanged.Count()==0)""")
    elif 'SPCUnitPanel' in name:
        vm.execute("""assert(LuaEvents.SPC_ExpeditionActivityChanged.Count()==1)
             publish();shutdown();assert(LuaEvents.SPC_ExpeditionActivityChanged.Count()==0)""")
    elif name == 'UI/ExpeditionSpyPopup':
        vm.execute('ShowMissionCompletedPopup();assert(baseCalls==1);OnShutdown();assert(nativeShutdowns==1)')
    elif name == 'UI/ExpeditionSpyChooser':
        vm.execute('Open();assert(baseCalls==1);shutdown()')
    elif name == 'UI/CityBannerManager_SPC_Levels':
        vm.execute('CityBanner:UpdateName();CityBanner:Uninitialize();assert(baseCalls==2);OnShutdown()')
    elif name == 'UI/CityBannerManager_SPC_TimedProject':
        vm.execute('CityBanner:UpdateProduction(nil);assert(baseCalls==1)')
    else:
        raise ValueError(name)
    return native_bases


def check_lua_references(entries):
    """Cross-check every UI entry, including the gallery and both banner extensions."""
    paths = {p.relative_to(MOD).with_suffix('').as_posix(): p for p in MOD.rglob('*.lua')}
    includes = re.compile(r"""(?:\binclude\s*\(?\s*|\bpcall\s*\(\s*include\s*,\s*)["']([^"']+)["']""")
    removed = PANEL | {'TimedProjectRead', 'GPPReadout', 'InspirationReadout', 'ExpeditionGateRead'}
    reached = set()
    pending = ['Gameplay', *entries, *BANNERS]
    while pending:
        name = pending.pop()
        if name in reached:
            continue
        reached.add(name)
        for dep in includes.findall(paths[name].read_text()):
            assert dep.removeprefix('UI/') not in removed, (name, dep)
            if dep not in paths:
                dep = 'UI/' + dep
            if dep in paths:
                pending.append(dep)
    assert reached == paths.keys(), paths.keys() - reached


def runtime(reduced, mode):
    blocked = [rt.GLOBALS.get(n, 'SPC' + n) for n in rt.OBSERVERS] if reduced else []
    profile = harness.PackageVFS(missing_include=mode, forbidden_globals=blocked)
    states = startup(profile)
    ack = check_failure(profile)
    game, ui, routes = rt.route_pair('enabled', profile)
    panel = rt.entry('UI/GPPRefresh', 'enabled', profile=profile)
    workers = rt.gpp(panel)
    for vm in (game, ui, panel):
        rt.ProductionSeparation().check_loads(vm)

    # The host discovers the Great Works extension through its wildcard include.
    root = XML.find('./InGameActions')
    assert [x.findtext('File') for x in root.findall('AddGameplayScripts')] == ['Gameplay.lua']
    entries = {x.findtext('File')[:-4] for x in root.findall('AddUserInterfaces')}
    entries.update(x.findtext('Properties/LuaReplace')[:-4] for x in root.findall('ReplaceUIScript'))
    optional = {'UI/' + name for name in REMOVED_UI}
    assert entries & optional == (set() if reduced else optional)
    entries -= optional
    assert len(entries) == 27
    gallery = {x.text[:-4] for x in root.findall('ImportFiles/File')
               if x.text.startswith('UI/GreatWorksOverview_') and x.text.endswith('.lua')}
    assert gallery == {'UI/GreatWorksOverview_SPCMeaning'} and not gallery & entries
    entries.update(gallery)
    if reduced:
        check_lua_references(entries)
    actions = standard_ui(profile, reduced)
    for name in sorted(entries - actions.keys()):
        actions[name] = host_ui(profile, name)
    assert len(actions) == 28 and actions.keys() == entries
    for name in BANNERS:
        actions[name] = host_ui(profile, name)
    return dict(services=states, after_failure=ack, routes=routes, workers=workers, ui=actions)


def trained_team():
    rows = []
    for via_entry in (False, True):
        vm, _ = samples.arrival('absent', via_entry)
        vm.execute("assert(reply.phase=='ARRIVED' and units[51].y==targetCity.y and plotReads==0)")
        rows.append(vm.eval('reply.phase,reply.unitID,units[51].x,units[51].y,placeCalls,storeWrites'))
    for failure, cause in (('noop', 'EXACT_PLACEMENT_REJECTED'), ('throw', 'NATIVE_TEST_ERROR')):
        vm, _ = samples.arrival('absent', True, failure)
        assert vm.eval('reply.phase,reply.stop') == ('HELD', cause)
    vm = samples.sleep('absent')
    vm.execute("""
      publish('SLEEP');assert(packets[1].Result=='ASLEEP' and packets[1].Owned)
      publish('RELEASE',true);assert(#packets==2 and packets[2].Result=='RELEASED')
      assert(sleepCalls==1 and wakeCalls==1 and table.concat(checks,',')=='SLEEP,ARMED')
    """)
    return rows


def main():
    if not __debug__ or harness.ROOT != Path.cwd() or sys.argv[1:] not in (['candidate'], ['develop']):
        raise RuntimeError('Use the candidate builder with assertions enabled')
    reduced = sys.argv[1] == 'candidate'
    counts = inventory(reduced)
    tests = production_tests()
    result = runtime(reduced, 'throw')
    if reduced:
        assert result == runtime(True, 'silent_nil')
    checks = dict(tests=tests, runtime=result, expedition=trained_team(), data=data())
    for name, module in list(sys.modules.items()):
        if name.startswith('test_') and getattr(module, '__file__', None):
            assert Path(module.__file__).resolve().is_relative_to(harness.ROOT / 'DevelopmentTests')
    Path('result.json').write_text(json.dumps(dict(inventory=counts, production=checks), sort_keys=True))


if __name__ == '__main__':
    main()
