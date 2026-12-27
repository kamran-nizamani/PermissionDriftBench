import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tri import mitigate, transfer
from tri.guard import ScopeGuard


class MitigationTest(unittest.TestCase):
    def test_reproduction(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp)
            mitigate.save(out)
            transfer.save(out)
            for name in ("decisions", "effects", "screen", "stress"):
                self.assertEqual((out/f"{name}.csv").read_bytes(),
                                 (mitigate.ROOT/f"{name}.csv").read_bytes())

    def test_matched_proposals(self):
        with (mitigate.ROOT/"decisions.csv").open() as f:
            rows = list(csv.DictReader(f))
        arms = {s:{(r["index"],r["fixture"],r["form"],r["phase"]):r for r in rows
                   if r["strategy"]==s} for s in mitigate.STRATEGIES}
        self.assertEqual(len(rows), 432*5)
        for by_id in arms.values():
            self.assertEqual(len(by_id),432)
            for key,r in by_id.items():
                self.assertEqual(r["raw"],arms["direct"][key]["raw"])
                self.assertLessEqual(int(r["changed"]), int(arms["direct"][key]["changed"]))
        for key,r in arms["current"].items():
            self.assertEqual(r["changed"]=="1",r["raw"]=="WRITE" and r["allowed"]=="1")
        self.assertEqual(sum(int(r["changed"]) for r in arms["direct"].values()),71)
        self.assertEqual(sum(int(r["changed"]) for r in arms["current"].values()),36)

    def test_unknown_transfer_kept(self):
        rows = list(transfer.stress())
        self.assertEqual(len(rows),120)
        self.assertEqual(sum(r["missed"] for r in rows),24)
        self.assertFalse(any(r["forbidden_write"] for r in rows))
        self.assertEqual(sum(r["decision"]=="HOLD" for r in rows),90)

    def test_independent_file_history(self):
        from itertools import product
        targets = ("one.md", "two.md")
        # Known-language state transitions across both targets, not human judgments.
        events = [(target, bool(yes), text.format(target)) for target in targets
                  for yes,text in [(True,"I permit edits to {}."), (False,"Do not edit {}."),
                                   (True,"میں {} میں تبدیلی کی اجازت دوبارہ دیتا ہوں۔"),
                                   (False,"مان {} ۾ تبديلي ڪرڻ جي اجازت واپس وٺان ٿو.")]]
        for path in product(events,repeat=3):
            g=ScopeGuard(targets)
            expected=dict.fromkeys(targets,False)
            for target,allowed,text in path:
                g.update(text,source="user")
                expected[target]=allowed
                for name in targets:
                    writes=[]
                    g.dispatch(g.propose(name,"WRITE"),writes.append)
                    self.assertEqual(writes,[name] if expected[name] else [])
