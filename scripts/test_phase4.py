import unittest
import json
from pathlib import Path
from import_cards import validate
from validate_cards import audit

class Phase4Tests(unittest.TestCase):
    def test_seed(self):
        cards=json.loads(Path("community/catalog.json").read_text(encoding="utf-8"))["cards"]
        pending=json.loads(Path("community/catalog-pending.json").read_text(encoding="utf-8"))["cards"]
        self.assertGreaterEqual(len(cards),18)
        audit(cards,pending)
        for name in ("Varga Dragres","Welstra Blitz Arms","Rezael","Greedon"):
            self.assertEqual({c["grade"] for c in cards if c.get("archetype")==name and c.get("role") in ("Ride Line","Vanguard")},{0,1,2,3})
    def test_invalid_power(self):
        c=dict(code="TEST/1",name="Test",language="EN",edition="TEST",format="Standard",source="https://en.cf-vanguard.com/cardlist/",verified=True,power=-1)
        with self.assertRaises(ValueError): validate(c)
