import json
import unittest
from pathlib import Path
from validate_cards import audit

class ExpansionRound3Tests(unittest.TestCase):
    def test_records(self):
        cards=json.loads(Path("community/catalog.json").read_text(encoding="utf-8"))["cards"]
        pending=json.loads(Path("community/catalog-pending.json").read_text(encoding="utf-8"))["cards"]
        audit(cards,pending)
        self.assertGreaterEqual(len(cards),92)
        by_code={c["code"]:c for c in cards}
        self.assertEqual(by_code["D-BT03/080EN"]["name"],"Desire Devil, Taida")
        self.assertEqual(by_code["D-PR/100EN"]["name"],"Desire Devil, Taida")
        self.assertEqual(by_code["DZ-BT04/008EN"]["name"],"Destined One of Exceedance, Impauldio")
