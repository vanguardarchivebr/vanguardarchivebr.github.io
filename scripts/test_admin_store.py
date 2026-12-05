import unittest
import tempfile
from pathlib import Path
from admin_store import Store
class StoreTests(unittest.TestCase):
    def test_persistence_backup_restore(self):
        c={"schemaVersion":1,"cards":[]};q={"cards":[]}
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"test.sqlite"
            s=Store(p,c,q);s.event("test");b=s.backup();s.close()
            s=Store(p,c,q);self.assertEqual(s.history()[0]["action"],"test")
            s.restore(b);self.assertEqual(s.history()[-1]["action"],"restore");s.close()
    def test_invalid_restore(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(Path(d)/"test.sqlite",{"cards":[]},{"cards":[]})
            with self.assertRaises(ValueError):s.restore({})
            self.assertEqual(s.catalog(),{"cards":[]});s.close()
