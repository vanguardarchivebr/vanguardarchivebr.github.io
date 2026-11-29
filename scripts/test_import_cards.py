import unittest
from import_cards import validate

class ImportTests(unittest.TestCase):
    def setUp(self):
        self.card = dict(code="TEST/001", name="Synthetic test", language="EN", edition="TEST", format="Standard", source="https://en.cf-vanguard.com/cardlist/", verified=True)
    def test_valid(self):
        self.assertEqual(validate(self.card), ("TEST/001","EN","TEST"))
    def test_unverified(self):
        with self.assertRaises(ValueError):
            validate(dict(self.card, verified=False))
    def test_external_source(self):
        with self.assertRaises(ValueError):
            validate(dict(self.card, source="https://example.org/"))
    def test_missing_code(self):
        with self.assertRaises(ValueError):
            validate(dict(self.card, code=""))
    def test_invalid_image(self):
        with self.assertRaises(ValueError):
            validate(dict(self.card, imageVerified=True, image="https://example.org/image.png"))
if __name__ == "__main__":
    unittest.main()
