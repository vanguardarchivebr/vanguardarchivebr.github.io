import unittest
from validate_cards import audit

class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.card = dict(code="TEST/001EN", name="Synthetic test", language="EN", edition="TEST", format="Standard", source="https://en.cf-vanguard.com/cardlist/", verified=False, imageVerified=False)

    def test_pending_allowed(self):
        self.assertEqual(audit([], [self.card]), (0, 1))

    def test_pending_not_publishable(self):
        with self.assertRaises(ValueError):
            audit([self.card], [])

    def test_approved_allowed(self):
        self.assertEqual(audit([dict(self.card, verified=True)], []), (1, 0))

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            audit([], [self.card, self.card])

    def test_overlap(self):
        with self.assertRaises(ValueError):
            audit([dict(self.card, verified=True)], [self.card])

    def test_invalid_source(self):
        with self.assertRaises(ValueError):
            audit([], [dict(self.card, source="https://example.com")])

    def test_pending_image_flag(self):
        with self.assertRaises(ValueError):
            audit([], [dict(self.card, imageVerified=True)])
