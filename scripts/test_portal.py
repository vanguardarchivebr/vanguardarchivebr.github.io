import unittest
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links=[]
        self.ids=[]
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if "id" in a: self.ids.append(a["id"])
        for key in ("href","src","action"):
            if key in a: self.links.append(a[key])

class PortalTests(unittest.TestCase):
    def test_pages(self):
        pages=list(Path("community").glob("*.html"))
        self.assertGreaterEqual(len(pages),7)
        for page in pages:
            with self.subTest(page=page):
                html=page.read_text(encoding="utf-8")
                self.assertIn('name="viewport"',html)
                self.assertIn('lang="pt-BR"',html)
                self.assertIn('aria-current="page"',html)
                parser=Links()
                parser.feed(html)
                self.assertEqual(len(parser.ids),len(set(parser.ids)))
                for link in parser.links:
                    u=urlsplit(link)
                    if not u.scheme and not u.netloc and u.path:
                        self.assertTrue((page.parent/u.path).exists(),link)
