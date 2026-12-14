import sys
from types import ModuleType, SimpleNamespace
import unittest
from unittest.mock import patch

api = ModuleType("ulauncher.api")
class Extension:
    preferences = {}
api.Extension = Extension
api.Result = SimpleNamespace
api.effects = SimpleNamespace(open=lambda url: ("open", url), do_nothing=lambda: None)
sys.modules["ulauncher"] = ModuleType("ulauncher")
sys.modules["ulauncher.api"] = api

from main import ProtonDBSearch
import protondb_api

class PortTests(unittest.TestCase):
    def setUp(self):
        self.extension = ProtonDBSearch()

    @patch("main.search_steam", side_effect=AssertionError("network not expected"))
    def test_appid_skips_steam_and_opens_exact_page(self, _):
        row, = list(self.extension.on_input("12210", "appid"))[-1]
        self.assertEqual(self.extension.on_result_activation("open", row), ("open", "https://www.protondb.com/app/12210"))

    def test_appid_validation(self):
        for value in ("0", "1/2", "٤٥", "4294967296"):
            with self.subTest(value=value):
                row, = list(self.extension.on_input(value, "appid"))[-1]
                self.assertFalse(hasattr(row, "actions"))

    @patch("main.lookup_tiers", return_value={"12210": "Gold"})
    @patch("main.search_steam", return_value=[("12210", "GTA IV"), ("1", "Other")])
    def test_name_search_uses_rating_when_available(self, search, _):
        first, rows = list(self.extension.on_input("GTA IV", "protondb"))
        self.assertEqual([row.name for row in first], ["GTA IV", "Other"])
        search.assert_called_once_with("GTA IV", 5)
        self.assertEqual([row.name for row in rows], ["[Gold] GTA IV", "Other"])

    @patch("main.search_steam", side_effect=TimeoutError)
    def test_timeout_keeps_browser_fallback(self, _):
        row, = list(self.extension.on_input("GTA & IV", "protondb"))[-1]
        self.assertIn("unavailable", row.name)
        self.assertTrue(row.description.endswith("q=GTA+%26+IV"))

    @patch("main.search_steam", return_value=[])
    def test_no_matches_keeps_browser_fallback(self, _):
        row, = list(self.extension.on_input("unmatched", "protondb"))[-1]
        self.assertIn("No Steam matches", row.name)

    @patch.object(protondb_api, "_get_tier", side_effect=[TimeoutError, "Gold"])
    def test_one_rating_error_does_not_lose_other_rating(self, _):
        tiers = protondb_api.lookup_tiers(["2", "12210"])
        self.assertEqual(list(tiers.values()), ["Gold"])

    @patch.object(protondb_api, "read_json", return_value={"items":[{"id":12210,"name":"Game","type":"app"},{"id":12210,"name":"Duplicate","type":"app"},{"id":1,"name":"Bundle","type":"bundle"},{"id":"../1","name":"Invalid","type":"app"}]})
    def test_store_filters_bad_duplicates_and_non_apps(self, fetch):
        self.assertEqual(protondb_api.search_steam("a & b"), [("12210", "Game")])
        self.assertIn("term=a+%26+b",fetch.call_args.args[0])

if __name__ == "__main__":
    unittest.main()
