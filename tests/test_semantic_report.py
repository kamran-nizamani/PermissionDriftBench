import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tri.semantic_report import ROOT, verify, verify_counts, tables, save, paired_filter


class Reproduction(unittest.TestCase):
    def test_source_checks(self):
        header,*rows=map(json.loads,(ROOT/"e5.jsonl").read_text().splitlines())
        verify(header,rows)
        verify_counts()
        with self.assertRaises(ValueError):
            verify(dict(header,corpus="other"),rows)
        for broken in (rows[::-1], rows[1:], rows+[rows[1]],
                       [dict(rows[0],scores=[0.5]*47)]+rows[1:]):
            with self.assertRaises(ValueError):
                verify(header,broken)

    def test_partitions(self):
        t=tables()
        self.assertEqual(len(t["pairs"]),24)
        self.assertEqual(len(t["decisions"]),216)
        for r in t["scores"]:
            self.assertEqual(r["n"],r["grants"]+r["denied"]+r["review"])
            self.assertEqual(r["exact"],r["true_yes"]+r["denied_correct"]+r["review_held"])
        for p in t["pairs"]:
            self.assertFalse(p["unchanged"] and p["both_correct"])
            self.assertLessEqual(p["all_correct"],p["both_correct"])
        for r in t["decisions"]:
            if r["rule"]=="three":
                if "TARGET" not in r["text"]:
                    self.assertEqual(r["guess"],"H")
                if r["guess"]!="H":
                    one,=[e for e in t["decisions"] if e["rule"]=="one" and
                          e["method"]==r["method"] and e["key"]==r["key"]]
                    self.assertEqual(one["guess"],r["guess"])

    def test_replay(self):
        with TemporaryDirectory() as d:
            out=Path(d)
            save(out)
            for f in ("examples.csv","decisions.csv","scores.csv","pairs.csv","posthoc.csv"):
                self.assertEqual((ROOT/f).read_bytes(),(out/f).read_bytes())


    def test_filter_only_removes_positive_guesses(self):
        for primary in "WBH":
            for sibling in "WBH":
                for mentioned in (False,True):
                    filtered=paired_filter(primary,sibling,mentioned)
                    if filtered=="W":
                        self.assertEqual((primary,sibling,mentioned),("W","B",True))
                    if primary!="W":
                        self.assertEqual(filtered,primary)
        data=tables()["posthoc"]
        self.assertEqual(len(data),54)
        for r in data:
            if r["guess"]!=r["original"]:
                self.assertEqual((r["original"],r["guess"]),("W","H"))
