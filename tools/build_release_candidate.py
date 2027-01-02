"""Build or recheck the approved local cleanup profile. Never install or publish it."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from tools.deploy import ROOT, no_symlinks, snapshot


MOD = ROOT / 'Mod'
PACKAGE = 'SpecializationP0'
MANIFEST = PACKAGE + '.modinfo'
OUTPUT = ROOT / 'local/release-candidates'
OBSERVER_UI = {'SPC_RuntimeAudit': 'RuntimeAudit', 'SPC_ErrorProbe': 'ErrorProbe'}
PANEL_UI = {'SPCP0_UI': 'P0Panel', 'SPC_B040_UnitSites': 'UnitSites'}
MODULES = (
    'Probe', 'PerformanceCounters', 'DiagnosticLog', 'ExpeditionTrainingDiagnostics',
    'ReadinessSummary', 'CarrierHealthTrace', 'CapitalInvestmentDiagnostics',
    'EventTimingDiagnostics', 'CultureDiagnostics', 'ResearchManuscriptDiagnostics',
    'PlaytestBoundaryDiagnostics', 'OwnershipDiagnostics', 'CrewCompletionDiagnostics',
    'RuntimeAuditCore',
)


def ui_files(actions):
    return {f'UI/{name}.{ext}' for name in actions.values() for ext in ('lua', 'xml')}


GROUPS = {
    'observers': {m + '.lua' for m in MODULES} | ui_files(OBSERVER_UI),
    'panels': ui_files(PANEL_UI) | {'GPPReadout.lua', 'InspirationReadout.lua', 'UI/TimedProjectRead.lua'},
    'legacy': {'ExpeditionGateRead.lua', 'UI/ExpeditionGateWindow.xml'},
}
OMIT = set.union(*GROUPS.values())
# These five files are registered only in Files or by their UI action.
DROP_IMPORTS = OMIT - ui_files(PANEL_UI) - {'UI/ExpeditionGateWindow.xml'}


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT).decode().strip()


def source():
    if git('status', '--porcelain', '--untracked-files=all', '--', 'Mod'):
        raise ValueError('Commit the reviewed Mod input first')
    commit = git('log', '-1', '--format=%H', '--', 'Mod')
    record = snapshot(MOD)
    paths = set(git('ls-tree', '-r', '--name-only', 'HEAD:Mod').splitlines())
    if paths != record['files'].keys() or len(paths) != 323:
        raise ValueError('Review the changed source inventory')
    build = re.search(r'P\.VERSION = "P0-B-(\d+\.(\d+))"', (MOD / 'RuntimeCore.lua').read_text())
    if not build or build[2] != record['version']:
        raise ValueError('Runtime version mismatch')
    return dict(commit=commit, tree=git('rev-parse', 'HEAD:Mod'), build='B' + build[1], **record)


def remove_entry(parent, element):
    # ElementTree keeps the whitespace before the next sibling on this element.
    index = list(parent).index(element)
    if index:
        parent[index - 1].tail = element.tail
    else:
        parent.text = element.tail
    parent.remove(element)


def filtered_manifest(raw, inventory):
    """Only the reviewed Files, common imports and four UI registrations may disappear."""
    doc = ET.fromstring(raw, parser=ET.XMLParser(target=ET.TreeBuilder(insert_comments=True)))
    files, = doc.findall('./Files')
    common, = doc.findall("./InGameActions/ImportFiles[@id='SPCP0_Common']")
    actions, = doc.findall('./InGameActions')
    paths = [x.text for x in files.findall('File')]
    if len(set(paths)) != len(paths) or set(paths) != set(inventory) - {MANIFEST}:
        raise ValueError('Duplicate or incomplete source inventory')
    for parent, expected in ((files, OMIT), (common, DROP_IMPORTS)):
        items = [x for x in parent.findall('File') if x.text in OMIT]
        if len(items) != len(expected) or {x.text for x in items} != expected:
            raise ValueError('Unexpected removal set for ' + parent.tag)
        for item in items:
            remove_entry(parent, item)
    for key, name in (OBSERVER_UI | PANEL_UI).items():
        action, = actions.findall(f"AddUserInterfaces[@id='{key}']")
        if [x.text for x in action.findall('File')] != [f'UI/{name}.xml']:
            raise ValueError('Changed UI registration ' + key)
        remove_entry(actions, action)
    remaining = set(paths) - OMIT
    for item in doc.findall('.//File') + doc.findall('.//LuaReplace'):
        if item.text not in remaining:
            raise ValueError('Unresolved package reference ' + str(item.text))
    return ET.tostring(doc, encoding='utf-8', xml_declaration=True) + b'\n'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def make_archive(folder, paths, archive):
    with ZipFile(archive, 'x') as target:
        for name in sorted(paths):
            entry = ZipInfo(f'{PACKAGE}/{name}', date_time=(1980, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            target.writestr(entry, (folder / name).read_bytes(), ZIP_DEFLATED, compresslevel=9)


def unpack_checked(archive, expected, dest):
    """Use only names from the source inventory. Verify the actual ZIP bytes before testing."""
    with ZipFile(archive) as z:
        if z.namelist() != [f'{PACKAGE}/{name}' for name in sorted(expected)]:
            raise ValueError('Unexpected ZIP paths, order or duplicate entries')
        for name in sorted(expected):
            data = z.read(f'{PACKAGE}/{name}')
            if sha(data) != expected[name]:
                raise ValueError('ZIP content differs from source projection ' + name)
            path = dest / name
            path.parent.mkdir(exist_ok=True, parents=True)
            with path.open('xb') as out:
                out.write(data)


def profile(folder, kind):
    """A fresh Python process, fixture tree and physical Mod for each run."""
    tests = git('ls-files', '-z', '--cached', '--others', '--exclude-standard', '--', 'DevelopmentTests')
    inputs = {}
    for rel in sorted(tests.rstrip('\0').split('\0')):
        path = folder / rel
        path.parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(no_symlinks(ROOT / rel), path)
        inputs[rel] = sha(path.read_bytes())
    # The Research summary fixture compares two legacy SQL files with git show 4f26050.
    # Only object history comes from Git. All current reads resolve inside this test tree.
    env = dict(os.environ, PYTHONPATH=str(folder / 'DevelopmentTests'),
               GIT_DIR=git('rev-parse', '--absolute-git-dir'), GIT_WORK_TREE=str(folder),
               GIT_OPTIONAL_LOCKS='0')
    for key in ('SPC_HD_DB', 'SPC_OFFICIAL_DB'):
        env[key] = str(Path(env[key]).resolve(strict=True))
    env['SPC_DEBUG_GAMEPLAY_DB'] = env['SPC_HD_DB']
    # Expected injected failures can write to stdout. On a real test failure keep both streams.
    process = subprocess.run([sys.executable, '-B', 'DevelopmentTests/release_profile.py', kind],
                             cwd=folder, env=env, capture_output=True, text=True)
    if process.returncode:
        sys.stderr.write(process.stdout + process.stderr)
        process.check_returncode()
    result = json.loads((folder / 'result.json').read_text())
    result['fixtures_sha256'] = sha(json.dumps(inputs, sort_keys=True).encode())
    result['missing_include'] = ['throw', 'silent_nil'] if kind == 'candidate' else []
    print(kind, result['inventory'], len(result['production']['tests']), 'checks passed', flush=True)
    return result


def compare(archive, original, expected):
    with TemporaryDirectory(prefix='spc-check-') as work:
        base = Path(work).resolve(strict=True)
        full, reduced = base / 'develop', base / 'candidate'
        shutil.copytree(MOD, full / 'Mod')
        unpack_checked(archive, expected, reduced / 'Mod')
        results = {}
        for name, root, files in (('develop', full, original), ('candidate', reduced, expected)):
            if snapshot(root / 'Mod')['files'] != files:
                raise ValueError('Unexpected profile input ' + name)
            results[name] = profile(root, name)
            if snapshot(root / 'Mod')['files'] != files:
                raise ValueError('Test changed the profile ' + name)
        for field in ('fixtures_sha256', 'production'):
            if results['develop'][field] != results['candidate'][field]:
                raise ValueError('Different profile results for ' + field)
        return results


def check_bundle(bundle, src, *, create):
    folder = bundle / PACKAGE
    archive = bundle / f"{PACKAGE}-{src['build']}.zip"
    manifest = filtered_manifest((MOD / MANIFEST).read_bytes(), src['files'])
    expected = {n: h for n, h in src['files'].items() if n not in OMIT}
    expected[MANIFEST] = sha(manifest)
    if create:
        for name in sorted(expected):
            out = folder / name
            out.parent.mkdir(exist_ok=True, parents=True)
            if name == MANIFEST:
                out.write_bytes(manifest)
            else:
                shutil.copyfile(MOD / name, out)
        make_archive(folder, expected, archive)
    candidate = snapshot(folder)
    if candidate['files'] != expected:
        raise ValueError('Unpacked candidate differs from source projection')
    digest = sha(no_symlinks(archive).read_bytes())
    checks = compare(archive, src['files'], expected)
    if source() != src or snapshot(folder) != candidate or sha(archive.read_bytes()) != digest:
        raise ValueError('Package changed during verification')
    report = dict(
        status='LOCAL_SIMULATION_PASS', source=src, candidate=candidate,
        archive=archive.name, archive_sha256=digest, builder_sha256=sha(Path(__file__).read_bytes()),
        verifier_sha256=sha((ROOT / 'DevelopmentTests/release_profile.py').read_bytes()),
        historical_sql_baseline=git('rev-parse', '4f26050'),
        omitted={k: sorted(v) for k, v in GROUPS.items()}, checks=checks,
    )
    receipt = no_symlinks(bundle / 'comparison.json')
    if create:
        with receipt.open('x', encoding='utf-8') as stream:
            json.dump(report, stream, indent=2, sort_keys=True, ensure_ascii=False)
            stream.write('\n')
    elif json.loads(receipt.read_text()) != report:
        raise ValueError('Recorded source, archive, tools or checks differ')
    return digest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify', action='store_true', help='Recheck the existing bundle without replacing it')
    args = parser.parse_args()
    src = source()
    target = no_symlinks(OUTPUT / (src['build'] + '-' + src['commit'][:12]))
    if args.verify:
        digest = check_bundle(target, src, create=False)
    else:
        if target.exists():
            raise FileExistsError('Existing local candidate. Use --verify to recheck it')
        OUTPUT.mkdir(exist_ok=True, parents=True)
        with TemporaryDirectory(dir=OUTPUT, prefix='.checking-') as tmp:
            stage = Path(tmp) / 'bundle'
            digest = check_bundle(stage, src, create=True)
            stage.rename(target)
    print('LOCAL_SIMULATION_PASS', target.relative_to(ROOT), 'ZIP SHA256', digest)


if __name__ == '__main__':
    main()
