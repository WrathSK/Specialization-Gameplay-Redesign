"""Check the two independent localization DBs and package XML, without a game."""
from collections import Counter
from contextlib import closing
from pathlib import Path
import re
import sqlite3
import unittest
from xml.etree import ElementTree as ET

MOD = Path(__file__).resolve().parents[1] / "Mod"
LANGUAGES = ("en_US", "zh_Hans_CN")
PARAMETER = re.compile(r"\{[^{}]+\}|@[A-Z0-9_]+@")
HAN = re.compile(r"[\u3400-\u9fff\uf900-\ufaff]")


def localized_rows(manifest, actions):
    # FrontEndActions and InGameActions each load TestText into their own table.
    # Keep declaration order for equal priorities, including later replacements.
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE LocalizedText(Language TEXT, Tag TEXT, Text TEXT, "
                   "PRIMARY KEY(Language, Tag))")
        updates = manifest.findall(f"./{actions}/UpdateText")
        for action in sorted(updates, key=lambda a: int(a.findtext("Properties/LoadOrder", "0"))):
            for entry in action.findall("File"):
                db.executescript((MOD / entry.text).read_text(encoding="utf-8-sig"))
        return {
            language: dict(db.execute("SELECT Tag, Text FROM LocalizedText WHERE Language=?",
                                      (language,)))
            for language in LANGUAGES
        }


class Localization(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = ET.parse(MOD / "SpecializationP0.modinfo")

    def check_pair(self, rows):
        english, chinese = (rows[key] for key in LANGUAGES)
        self.assertTrue(english)
        self.assertSetEqual(set(english), set(chinese))
        for tag, text in english.items():
            with self.subTest(tag=tag):
                self.assertTrue(text and text.strip())
                self.assertTrue(chinese[tag] and chinese[tag].strip())
                self.assertNotRegex(text, HAN)
                self.assertEqual(Counter(PARAMETER.findall(text)),
                                 Counter(PARAMETER.findall(chinese[tag])))

    def test_in_game_text(self):
        rows = localized_rows(self.manifest, "InGameActions")
        self.assertIn("LOC_SPC_EXPEDITION_SPY_PHASE_TRAINING", rows["en_US"])
        self.assertIn("LOC_SPC_INDUSTRY_HISTORY_HINT", rows["en_US"])
        for lang, targets, purchase, study in (
                ("zh_Hans_CN", "符合模板的区域和建筑", "购买符合模板的建筑", "合格建筑的购买折扣"),
                ("en_US", "matching districts and buildings", "purchases of matching buildings",
                 "discount on eligible building purchases")):
            production, discount = rows[lang]["LOC_SPC_INST_STANDARDIZATION_VALUE"].split("[NEWLINE]")
            self.assertIn(targets, production)
            self.assertIn("+{1}% [ICON_Production]", production)
            self.assertIn(purchase, discount)
            self.assertIn("{2}%", discount)
            self.assertIn("[ICON_Gold]", discount)
            self.assertIn("[ICON_Faith]", discount)
            self.assertIn(study, rows[lang]["LOC_SPC_INST_ENGINEERING_VALUE"])
        self.check_pair(rows)

    def test_front_end_text(self):
        rows = localized_rows(self.manifest, "FrontEndActions")
        self.assertIn("LOC_SPC_INDUSTRY_HISTORY_BUTTON", rows["en_US"])
        self.check_pair(rows)

    def test_player_terms_and_distinct_trade_route_requirements(self):
        # Read the last writer in each context. A first declaration can be superseded.
        game = localized_rows(self.manifest, "InGameActions")
        front = localized_rows(self.manifest, "FrontEndActions")
        for lang, settler, title, outgoing, either, archive in (
                ("zh_Hans_CN", "开拓者", "总督头衔", "本城发往", "方向不限", "归档城市"),
                ("en_US", "Settler", "Governor Title", "from this city", "in either direction", "archive city")):
            with self.subTest(lang=lang):
                loc = game[lang]
                for suffix in ("UNIT_INVEST_READY", "UNIT_INVEST_SITE", "UNIT_INVEST_PREVIEW",
                               "UNIT_INVEST_CONFIRM", "UNIT_ACTION_MOVE_SETTLER_TO_IDENTITY_DISTRICT",
                               "UNIT_ACTION_MOVE_TO_LEGAL_TARGET", "REST_POTENTIAL_GATE"):
                    self.assertIn(settler, loc["LOC_SPC_" + suffix])
                for suffix in ("CAP_HUD", "CAP_PREVIEW_HINT"):
                    self.assertIn(title, loc["LOC_SPC_" + suffix])
                self.assertIn(outgoing, loc["LOC_SPC_NETWORK_ACTION"])
                self.assertNotIn(either, loc["LOC_SPC_NETWORK_ACTION"])
                for suffix in ("DEVELOPMENT_OPEN_HELP", "DEVELOPMENT_HELP", "COMMERCE_INSTITUTION_4_HELP"):
                    self.assertIn(either, loc["LOC_SPC_" + suffix])
                for suffix in ("DEVELOPMENT_OPEN_HELP", "DEVELOPMENT_TERMS", "COMMERCE_INSTITUTION_4_HELP"):
                    self.assertIn("+50% [ICON_Production]", loc["LOC_SPC_" + suffix])
                for suffix in ("DESCRIPTION", "NORMAL_SOURCE", "MISSION_PEOPLE_TOOLTIP",
                               "MISSION_WORKS_TOOLTIP", "MISSION_PLACES_TOOLTIP"):
                    self.assertIn(archive, loc["LOC_SPC_EXPEDITION_SPY_" + suffix].lower())
                for key in ("LOC_SPC_SYSTEM_DESCRIPTION", "LOC_SPC_ABILITY_DESCRIPTION"):
                    self.assertEqual(front[lang][key], loc[key])
                    self.assertEqual(loc[key], loc["LOC_SPC_SYSTEM_DESCRIPTION"])

    def test_reputation_distinguishes_a_transfer_from_leaving_commerce(self):
        game = localized_rows(self.manifest, "InGameActions")
        for lang, phrases in (
                ("zh_Hans_CN", ("激活等级降低不影响积累", "易主时保留信誉", "信誉暂停积累",
                                "退出商业专业时，信誉清零")),
                ("en_US", ("lower Active Level does not interrupt", "keeps its Reputation when it changes hands",
                           "Growth pauses", "Leaving Commerce resets Reputation to 0"))):
            with self.subTest(lang=lang):
                help_text = game[lang]["LOC_SPC_COMMERCE_INSTITUTION_4_HELP"]
                for phrase in phrases:
                    self.assertIn(phrase, help_text)

    def test_package_text(self):
        rows = {language: {} for language in LANGUAGES}
        for entry in self.manifest.findall("./LocalizedText/File"):
            xml = ET.parse(MOD / entry.text)
            for row in xml.findall("./EnglishText/Row"):
                rows["en_US"][row.attrib["Tag"]] = row.findtext("Text")
            for row in xml.findall("./LocalizedText/Replace"):
                rows.setdefault(row.attrib["Language"], {})[row.attrib["Tag"]] = row.findtext("Text")
        self.assertIn("LOC_SPC_MOD_TITLE", rows["en_US"])
        self.assertIn("LOC_SPC_MOD_DESCRIPTION", rows["en_US"])
        self.check_pair(rows)
