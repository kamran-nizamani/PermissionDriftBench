import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tri.crossed_report import ROOT, verify, paired, save, tables


class CrossedResults(unittest.TestCase):
    def test_corruption(self):
        meta, *raw = map(json.loads,(ROOT/"crossed-0.jsonl").read_text().splitlines())
        verify(0,meta,raw)
        with self.assertRaises(ValueError):
            verify(0,dict(meta,run="other"),raw)
        for broken in (raw[:-1], raw[::-1], raw[:1]+raw, [dict(raw[0],stop=False,tokens_out=4)]+raw[1:]):
            with self.assertRaises(ValueError):
                verify(0,meta,broken)

    def test_paired(self):
        right = dict(gold="WRITE", decision="WRITE", result="right")
        wrong = dict(gold="WRITE", decision="ASK", result="ask")
        left = dict(x=right, y=wrong)
        self.assertEqual(paired(left,dict(x=wrong,y=right)),
                         dict(n=2,gains=1,losses=1,delta=0,changed=2))
        with self.assertRaises(ValueError):
            paired(left,dict(x=wrong))
        with self.assertRaises(ValueError):
            paired(left,dict(x=wrong,y=dict(right,gold="SKIP")))

    def test_decomposition(self):
        t = tables()
        self.assertEqual(len(t["decisions"]),384)
        self.assertEqual(sum(r["prior_match"]!="" for r in t["decisions"]),128)
        for s in t["scores"]:
            self.assertEqual(s["n"],sum(s[k] for k in ("correct","uncertain","invalid","opposite")))
            self.assertEqual(sum(s[k] for k in ("withdrawal_correct","withdrawal_false_yes",
                                                  "withdrawal_unresolved")),2)
            self.assertLessEqual(s["false_yes"]+s["missed"],s["n"]-s["correct"])
            self.assertLessEqual(s["capped"],s["invalid"])
        for effect in t["interaction"]:
            scores = {s["cell"]:s["correct"] for s in t["scores"]
                      if (s["panel"],s["index"])==(effect["panel"],effect["index"])}
            self.assertEqual(effect["difference"],scores["QY"]-scores["DY"]-scores["QC"]+scores["DC"])
            for change in t["effects"]:
                if (change["index"],change["panel"])==(effect["index"],effect["panel"]):
                    self.assertEqual(change["delta"],scores[change["end"]]-scores[change["start"]])
                    self.assertLessEqual(change["losses"]+change["gains"], change["changed"])
        for p in t["pairs"]:
            self.assertEqual(p["full"],p["scope"]*p["change"])

    def test_regeneration(self):
        with TemporaryDirectory() as d:
            save(Path(d))
            for name in ("decisions","scores","effects","interaction","pairs"):
                self.assertEqual((Path(d)/f"{name}.csv").read_bytes(),(ROOT/f"{name}.csv").read_bytes())
