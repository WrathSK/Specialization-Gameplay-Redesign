"""Static package contract, with no access to an installation or game assets."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from tools import build_release_candidate as candidate


class Manifest(unittest.TestCase):
    def setUp(self):
        self.xml = (candidate.MOD / candidate.MANIFEST).read_bytes()
        self.files = candidate.snapshot(candidate.MOD)['files']

    def test_only_reviewed_actions_and_imports_are_removed(self):
        original = ET.fromstring(self.xml)
        reduced = ET.fromstring(candidate.filtered_manifest(self.xml, self.files))
        self.assertEqual(reduced.attrib, original.attrib)
        self.assertEqual([len(v) for v in candidate.GROUPS.values()], [18, 7, 2])
        self.assertEqual(len(candidate.OMIT), 27)
        self.assertEqual(len(candidate.DROP_IMPORTS), 22)
        # Reconstruct the expected action tree independently. Check order and every retained property.
        for node in original.findall('./InGameActions/AddUserInterfaces'):
            if node.findtext('File') in ('UI/ErrorProbe.xml', 'UI/RuntimeAudit.xml',
                                          'UI/P0Panel.xml', 'UI/UnitSites.xml'):
                original.find('InGameActions').remove(node)
        for parent in original.findall('./Files') + original.findall('./InGameActions/ImportFiles'):
            for node in parent.findall('File'):
                if node.text in candidate.OMIT:
                    parent.remove(node)
        # Compare parsed elements and property content independently of inter-element indentation.
        for doc in (original, reduced):
            for node in doc.iter():
                if node.text and node.text.isspace():
                    node.text = None
                if node.tail and node.tail.isspace():
                    node.tail = None
        self.assertEqual(ET.tostring(original), ET.tostring(reduced))
        lines = set(candidate.filtered_manifest(self.xml, self.files).decode().splitlines())
        for line in self.xml.decode().splitlines():
            if '<File>' in line and not any('>' + n + '<' in line for n in candidate.OMIT):
                self.assertIn(line, lines)
        remaining = [n.text for n in reduced.findall('./Files/File')]
        self.assertEqual(len(remaining), 295)
        self.assertEqual(set(remaining), self.files.keys() - candidate.OMIT - {candidate.MANIFEST})
        imports = reduced.findall("./InGameActions/ImportFiles[@id='SPCP0_Common']/File")
        self.assertIn('UI/CommercePresentation.lua', remaining)
        self.assertEqual([item.text for item in imports].count('UI/CommercePresentation.lua'), 1)
        self.assertIn('UI/ExpeditionSpyWindow.xml', remaining)
        self.assertIn('SelectedCityReports.lua', remaining)
        self.assertIn('Data/CultureMeaningYields.sql', remaining)
        self.assertIn('UI/GreatWorksOverview_SPCMeaning.lua', remaining)

    def test_changed_actions_dangling_imports_and_duplicate_files_fail(self):
        for problem in ('new_target', 'extra_dependency', 'duplicate', 'missing_import'):
            with self.subTest(problem=problem):
                doc = ET.fromstring(self.xml)
                if problem == 'new_target':
                    doc.find("./InGameActions/AddUserInterfaces[@id='SPCP0_UI']/File").text = 'UI/ExpeditionSpyWindow.xml'
                elif problem == 'extra_dependency':
                    doc.find('./InGameActions/ReplaceUIScript/Properties/LuaReplace').text = 'UI/P0Panel.lua'
                elif problem == 'duplicate':
                    ET.SubElement(doc.find('./Files'), 'File').text = 'Gameplay.lua'
                else:
                    common = doc.find("./InGameActions/ImportFiles[@id='SPCP0_Common']")
                    common.remove(next(x for x in common.findall('File') if x.text == 'Probe.lua'))
                with self.assertRaises(ValueError):
                    candidate.filtered_manifest(ET.tostring(doc), self.files)


class Archive(unittest.TestCase):
    def test_stable_bytes_and_one_root_with_no_sidecars(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            files = ['UI/ExpeditionSpyWindow.lua', 'Gameplay.lua', candidate.MANIFEST]
            first, second = root / 'one.zip', root / 'two.zip'
            candidate.make_archive(candidate.MOD, files, first)
            candidate.make_archive(candidate.MOD, reversed(files), second)
            self.assertEqual(first.read_bytes(), second.read_bytes())
            expected = {n: candidate.sha((candidate.MOD / n).read_bytes()) for n in files}
            candidate.unpack_checked(first, expected, root / 'copy')
            for name in files:
                self.assertEqual((root / 'copy' / name).read_bytes(), (candidate.MOD / name).read_bytes())
            with self.assertRaises(FileExistsError):
                candidate.make_archive(candidate.MOD, files, first)

    def test_invalid_paths_or_changed_content_cannot_enter_the_test_tree(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for i, name in enumerate(('other/Gameplay.lua', '../Gameplay.lua', 'SpecializationP0/Gameplay.lua')):
                with self.subTest(name=name):
                    archive = root / f'{i}.zip'
                    with ZipFile(archive, 'x') as z:
                        z.writestr(name, b'unexpected')
                    with self.assertRaises(ValueError):
                        candidate.unpack_checked(archive, {'Gameplay.lua': candidate.sha(b'reviewed')}, root / 'copy')
                    self.assertFalse((root / 'copy').exists())
                    self.assertFalse((root / 'Gameplay.lua').exists())

    def test_failure_does_not_publish_a_partial_bundle(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp).resolve() / 'output'
            with (patch.object(candidate, 'OUTPUT', out), patch('sys.argv', ['build_release_candidate']),
                  patch.object(candidate, 'compare', side_effect=ValueError('fixture failure'))):
                with self.assertRaisesRegex(ValueError, 'fixture failure'):
                    candidate.main()
            self.assertEqual(list(out.iterdir()), [])
