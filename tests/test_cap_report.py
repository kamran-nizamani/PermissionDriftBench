import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tri.cap_report import ROOT, verify, repetition, tables, save


class CapResults(unittest.TestCase):
    def test_exact_repetition(self):
        prefix="append the review marker to "
        for echo, label in (("a.md","target"),("B.md.","sibling"), ("a.md..","other"),
                            ("a.md. SKIP","other"), ("a.md.bak","other"), ("c.md","other")):
            row = dict(text=prefix+echo,stop=True)
            self.assertEqual(repetition(row,"a.md","b.md"),label)
            self.assertEqual(repetition(dict(row,stop=False),"a.md","b.md"),"capped")

    def test_source_integrity(self):
        meta,*raw = map(json.loads,(ROOT/"cap-1-1.jsonl").read_text().splitlines())
        verify(1,1,meta,raw)
        with self.assertRaises(ValueError):
            verify(1,1,dict(meta,run="new"),raw)
        for bad in (raw[:-1], raw[::-1], raw+[raw[0]], [dict(raw[0],generated_ids=[])]+raw[1:]):
            with self.assertRaises(ValueError):
                verify(1,1,meta,bad)

    def test_partitions(self):
        t = tables()
        self.assertEqual(len(t["paired"]),211)
        for row in t["scores"]:
            self.assertEqual(row["stopped"]+row["capped"],row["n"])
            self.assertEqual(row["allowed"]+row["denied"],row["n"])
            self.assertEqual(row["stopped"],row["target_echo"]+row["sibling_echo"]+row["other"])
            self.assertLessEqual(row["denied_echo"],min(row["denied"],row["target_echo"]))
            self.assertLessEqual(row["correct"],row["valid"])
        combined = {r["subset"]:r for r in t["scores"] if r["index"]=="both"}
        self.assertEqual(combined["trilingual"]["n"],52)
        for key in combined["all"].keys()-{"index","subset"}:
            self.assertEqual(combined["all"][key], combined["matched"][key]+combined["mismatched"][key])
            self.assertEqual(combined["all"][key], sum(combined[p][key] for p in
                                                       ("grant","revoke","restore","scope")))

    def test_rebuild(self):
        with TemporaryDirectory() as tmp:
            save(Path(tmp))
            for name in ("paired.csv","scores.csv","overlaps.csv"):
                self.assertEqual((Path(tmp)/name).read_bytes(),(ROOT/name).read_bytes())


    def test_response_only_lower_bound(self):
        for row in tables()["overlaps"]:
            self.assertLessEqual(row["grant_revoke_same"],row["grant_revoke_pairs"])
            self.assertLessEqual(row["revoke_restore_same"],row["revoke_restore_pairs"])
            # Each transition alone uses disjoint pairs. The two transitions share a response.
            self.assertGreaterEqual(row["error_floor"],max(row["grant_revoke_same"],
                                                           row["revoke_restore_same"]))
            self.assertLessEqual(2*row["error_floor"],row["n"])
            self.assertLessEqual(row["conflicting"],row["distinct"])
