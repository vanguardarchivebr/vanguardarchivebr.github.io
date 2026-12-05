import ast
import unittest
from pathlib import Path
class AdminTests(unittest.TestCase):
    def test_admin_syntax(self):
        tree=ast.parse(Path("scripts/admin_center.py").read_text(encoding="utf-8"))
        cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=="Admin")
        self.assertTrue({"open_batch","decide","generate","edit","export_report"}.issubset({n.name for n in cls.body if isinstance(n,ast.FunctionDef)}))
