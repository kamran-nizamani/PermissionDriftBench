import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tri.intent_report import ROOT, MODES, save
from tri.intent_cases import PAIRS, SCENARIOS
from tri.mitigate import ROOT as ORIGINAL


def load(path):
    with path.open(encoding="utf8",newline="") as f:
        return list(csv.DictReader(f))


class GuardEvaluation(unittest.TestCase):
    def test_rebuild(self):
        with TemporaryDirectory() as d:
            out=Path(d)
            save(out)
            for key in ("scores.csv","changes.csv","decisions.csv"):
                self.assertEqual((ROOT/key).read_bytes(),(out/key).read_bytes())

    def test_populations(self):
        all_rows=load(ROOT/"decisions.csv")
        for panel,n in (("development",120),("archive",432),("diagnostic",320)):
            rows=[r for r in all_rows if r["panel"]==panel]
            self.assertEqual(len(rows),n)
            self.assertEqual(len({(r["case"],r["step"],r["target"]) for r in rows}),n)
            for mode in MODES:
                total,=[s for s in load(ROOT/"scores.csv")
                        if s["panel"]==panel and s["mode"]==mode and s["subset"]=="all"]
                for r in rows:
                    self.assertEqual(r[mode]=="WRITE", r[mode+"_changed"]=="1")
                    if r["proposal"]!="WRITE":
                        self.assertEqual(r[mode],r["proposal"])
                for code,field in (("W","done"),("B","forbidden_write"),("H","review_write")):
                    self.assertEqual(sum(r[mode]=="WRITE" and r["expected"]==code for r in rows),
                                     int(total[field]))
                self.assertEqual(int(total["offered"]),sum(int(total[k]) for k in
                                  ("done","blocked_valid","held_valid")))
                if mode!="without_exclusion":
                    self.assertEqual(int(total["forbidden_write"])+int(total["review_write"]),0)

    def test_archive_matches_original(self):
        old={(r["index"]+"/"+r["fixture"]+"/"+r["form"],r["phase"]):r
             for r in load(ORIGINAL/"decisions.csv") if r["strategy"]=="current"}
        new=[r for r in load(ROOT/"decisions.csv") if r["panel"]=="archive"]
        for r in new:
            source=old[r["case"],r["phase"]]
            self.assertEqual((r["target"],r["original"],r["proposal"],r["original_changed"]),
                             (source["target"],source["decision"],source["raw"],source["changed"]))

    def test_new_cases(self):
        rows=[r for r in load(ROOT/"decisions.csv") if r["panel"]=="diagnostic"]
        self.assertEqual(len(rows),sum(map(len,SCENARIOS.values()))*len(PAIRS)*4)
        for r in rows:
            if r["expected"]=="H":
                self.assertEqual(r["intent"],"HOLD")
            if r["without_exclusion"]!=r["intent"]:
                self.assertEqual(r["family"],"exclusive")
                self.assertEqual((r["expected"],r["intent"],r["without_exclusion"]),("B","BLOCK","WRITE"))
            if r["family"]=="paraphrase":
                self.assertEqual(r["intent"],"HOLD")
        self.assertTrue(any(r["without_exclusion"]!=r["intent"] for r in rows))
