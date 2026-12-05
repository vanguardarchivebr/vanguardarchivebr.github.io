import unittest
from batch_audit import plan,apply,digest
def card(code="TEST/001EN",name="Example"):
    return dict(code=code,name=name,language="EN",edition="TEST",format="Standard",source="https://en.cf-vanguard.com/cardlist/",verified=True,nation="Dark States")
def payload(*cards): return dict(schemaVersion=1,authorizedExport=True,cards=list(cards))
class BatchTests(unittest.TestCase):
    def setUp(self):
        self.c={"schemaVersion":1,"cards":[card()]}
        self.q={"schemaVersion":1,"cards":[]}
    def test_duplicate(self):
        b=payload(card(),card())
        r=plan(self.c,self.q,b)
        self.assertEqual(r["duplicates"],1)
        self.assertEqual(r["statuses"],{"unchanged":1})
    def test_conflict(self):
        r=plan(self.c,self.q,payload(card(),card(name="Other")))
        self.assertEqual(len(r["rejected"]),1)
        self.assertFalse(r["entries"])
    def test_changes(self):
        r=plan(self.c,self.q,payload(card(name="Other")))
        self.assertEqual(r["entries"][0]["changes"]["name"],{"before":"Example","after":"Other"})
    def test_reprint(self):
        r=plan(self.c,self.q,payload(card("TEST/002EN")))
        self.assertEqual(len(r["entries"][0]["sameNameOtherCodes"]),1)
    def test_approval(self):
        b=payload(card("TEST/002EN","New"))
        r=plan(self.c,self.q,b)
        a=dict(reportHash=digest(r),reviewer="Editor",decisions=[dict(id=r["entries"][0]["id"],action="approve",evidence=card()["source"],note="Checked")])
        self.assertEqual(len(apply(self.c,self.q,b,r,a)["cards"]),2)
        self.assertEqual(len(self.c["cards"]),1)
        a["reportHash"]="wrong"
        with self.assertRaises(ValueError): apply(self.c,self.q,b,r,a)
    def test_pending(self):
        q={"cards":[dict(card("TEST/002EN"),verified=False,imageVerified=False)]}
        r=plan(self.c,q,payload(card("TEST/002EN")))
        self.assertEqual(r["entries"][0]["status"],"pending_overlap")
    def test_invalid(self):
        r=plan(self.c,self.q,payload(dict(card(),source="https://example.com")))
        self.assertEqual(len(r["rejected"]),1)
    def test_unauthorized(self):
        with self.assertRaises(ValueError): plan(self.c,self.q,{"cards":[]})
    def test_image(self):
        r=plan(self.c,self.q,payload(dict(card(),imageVerified=True,image=card()["source"])))
        self.assertEqual(len(r["rejected"]),1)
