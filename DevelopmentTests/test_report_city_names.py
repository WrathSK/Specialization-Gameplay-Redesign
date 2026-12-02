"""B553 (2026-12-01): player-facing report headers localize the city name.

The Era Dialogue and Industrial Standardization reports printed the raw
LOC_CITY_NAME_* key (B552 native smoke, S1172). Static check only.
"""
import re
import unittest
from pathlib import Path

MOD = Path(__file__).resolve().parents[1] / 'Mod'


class CityNames(unittest.TestCase):
    def test_headers_use_locale_lookup(self):
        d = (MOD / 'DialogueProjects.lua').read_text()
        s = (MOD / 'StandardizationEffects.lua').read_text()
        self.assertIn("'时代对话｜'..Locale.Lookup(c:GetName())", d)
        self.assertEqual(s.count("'工业标准化 | '..Locale.Lookup(c:GetName())"), 3)
        for text in (d, s):
            self.assertIsNone(re.search(r"\.\.\s*c:GetName\(\)", text))


if __name__ == '__main__':
    unittest.main()
