import json
import unittest
from pathlib import Path
from validate_cards import audit
class MilestoneTests(unittest.TestCase):
    def test_catalog(self):
        cards=json.loads(Path("community/catalog.json").read_text(encoding="utf-8"))["cards"]
        pending=json.loads(Path("community/catalog-pending.json").read_text(encoding="utf-8"))["cards"]
        audit(cards,pending)
        self.assertGreater(len(cards),100)
        self.assertTrue({"D-BT11/004EN","DZ-BT04/013EN","DZ-BT04/004EN"}.issubset({c["code"] for c in cards}))
