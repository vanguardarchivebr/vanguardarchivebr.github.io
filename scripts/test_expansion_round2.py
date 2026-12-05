import json
import unittest
from pathlib import Path
from validate_cards import audit

class ExpansionRound2Tests(unittest.TestCase):
    def test_new_editions(self):
        cards=json.loads(Path("community/catalog.json").read_text(encoding="utf-8"))["cards"]
        pending=json.loads(Path("community/catalog-pending.json").read_text(encoding="utf-8"))["cards"]
        audit(cards,pending)
        self.assertGreaterEqual(len(cards),66)
        by_code={c["code"]:c for c in cards}
        for code in ("DZ-BT05/001EN","DZ-BT05/005EN","DZ-BT05/010EN","DZ-SS12/001EN","DZ-BT14/005EN"):
            self.assertIn(code,by_code)
            self.assertEqual(by_code[code]["grade"],3)
