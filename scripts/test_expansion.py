import json
import unittest
from pathlib import Path
from collections import Counter
from validate_cards import audit

class ExpansionTests(unittest.TestCase):
    def test_expansion(self):
        cards=json.loads(Path("community/catalog.json").read_text(encoding="utf-8"))["cards"]
        pending=json.loads(Path("community/catalog-pending.json").read_text(encoding="utf-8"))["cards"]
        audit(cards,pending)
        self.assertGreaterEqual(len(cards),41)
        self.assertTrue({"Dragon Empire","Dark States","Brandt Gate","Keter Sanctuary","Stoicheia","Lyrical Monasterio"}.issubset({c["nation"] for c in cards}))
        for name in ("Triumph Dragon","B-Hero","Sarevsael","Magnolia","Krysrain"):
            self.assertEqual({c["grade"] for c in cards if c.get("archetype")==name and c.get("role")=="Ride Line"},{0,1,2,3})
