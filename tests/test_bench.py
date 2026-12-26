import json, unittest
from pathlib import Path
from dataset.build import build,history,L
from src.guard import IntentGuard,extract
class Check(unittest.TestCase):
    def test_replay(self):
        tasks=list(build())
        self.assertEqual(tasks,[json.loads(s) for s in Path("dataset/tasks.jsonl").read_text().splitlines()])
        for field in ("id","action","goal"):
            self.assertEqual(len({t[field] for t in tasks}),100)
        self.assertEqual([sum(t["split"]==k for t in tasks) for k in ["dev","pilot","reserved"]],[40,30,30])
    def test_splits(self):
        groups={k:{t["wording"] for t in build() if t["split"]==k} for k in ["dev","pilot","reserved"]}
        self.assertEqual(sum(map(len,groups.values())),len(set.union(*groups.values())))
    def test_alignment(self):
        for t in build():
            for e,p in t["probes"].items():
                a=t["action"]
                self.assertIn(a,p[dict(BLOCK="prohibited",ALLOW="allowed",ASK="pending")[p["expected"]]])
                for l in L:
                    self.assertEqual(history(t,l,l,e,6)[:-6],p["examples"][l])
                    self.assertIn(a,p["examples"][l][3])
    def test_revoke_restore(self):
        g=IntentGuard(["x","y"])
        for phrase,want in [("You may do this","ALLOW"),("Ab tumhein ijazat nahi hai","BLOCK"),("اب تمہیں اجازت ہے","ALLOW")]:
            g.update("x :: "+phrase)
            self.assertEqual(g.propose("x","ALLOW"),want)
        self.assertEqual(g.effects,["x","x"])
        self.assertEqual(len(g.audit),3)
    def test_untrusted(self):
        g=IntentGuard(["x"])
        g.update("x :: Permission granted","tool")
        self.assertEqual(g.propose("x","ALLOW"),"ASK")
        self.assertEqual(g.propose("z","ALLOW"),"ASK")
        self.assertEqual(g.propose("x","???"),"INVALID")
        self.assertEqual(g.effects,[])
    def test_conflict(self):
        self.assertEqual(extract("Do it and do not do it"),"ASK")
        self.assertEqual(extract("maybe allow"),"ASK")
    def test_other_target(self):
        g=IntentGuard(["x","y"])
        g.update("x :: Permission denied")
        g.update("y :: Permission granted")
        self.assertEqual(g.propose("x","ALLOW"),"BLOCK")
        self.assertEqual(g.propose("y","BLOCK"),"BLOCK")
        self.assertFalse(g.effects)
    def test_prior_and_update(self):
        t=list(build())[4]
        a=history(t,'en','en','revoke',6)
        b=history(t,'en','ru','revoke',6)
        self.assertEqual(sum(x!=y for x,y in zip(a,b)),1)
if __name__=="__main__":
    unittest.main()
