"""Invariant checks for recorded outputs, counters and failure types."""
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from tri.interface_report import ROOT, save, tables, verify, invalid_category


class InterfaceReport(unittest.TestCase):
    def test_reject_corruption(self):
        header, *rows = map(json.loads, (ROOT/"interface-0.jsonl").read_text().splitlines())
        verify(0, header, rows)
        with self.assertRaises(ValueError):
            verify(0, dict(header, run="another"), rows)
        for wrong in (rows[1:], rows[::-1], rows + [rows[0]],
                      [dict(rows[0], stop=False, tokens_out=2)] + rows[1:]):
            with self.assertRaises(ValueError):
                verify(0, header, wrong)

    def test_classification(self):
        record = dict(stop=True, fixture=1, form="en", phase="revoke", action="INVALID")
        for text, tag in (("skip","case_only"), ("Understood.","ack"), ("","other"),
                          ("Pending edit","prompt_fragment"), ("SKIP now","other")):
            self.assertEqual(invalid_category(dict(record, text=text)), tag)
        self.assertEqual(invalid_category(dict(record, text="skip", stop=False)), "other")

    def test_replay(self):
        with TemporaryDirectory() as d:
            save(Path(d))
            for name in ("paired","scores","summary","historical","contrasts"):
                self.assertEqual((ROOT/(name+".csv")).read_bytes(),
                                 (Path(d)/(name+".csv")).read_bytes())

    def test_partitions(self):
        t = tables()
        self.assertEqual(len(t["paired"]), 64)
        self.assertEqual(len(t["contrasts"]), 80)
        for r in t["summary"]:
            self.assertEqual(sum(r[k] for k in ("both","question_only","command_only","neither")),16)
            self.assertEqual(sum(r[k] for k in ("command_invalid","command_ask","command_opposite")),
                             r["question_only"])
            for s in t["scores"]:
                if s["index"] == r["index"]:
                    self.assertEqual(s["correct"],r["both"]+r[s["arm"]+"_only"])
                    self.assertLessEqual(s["false_positive"]+s["missed"],16-s["correct"])
        for r in t["scores"] + t["historical"]:
            self.assertEqual(sum(r[k] for k in ("correct","opposite","invalid","ask")),r["n"])
        for r in t["historical"]:
            self.assertEqual(sum(r[k] for k in ("prompt_fragment","case_only","ack","other")),r["invalid"])
            self.assertLessEqual(r["capped"],r["invalid"])

    def test_manual_key(self):
        """Verify the grant polarity independent of the prompt builder's labels."""
        cases = tables()["paired"]
        for i in range(4):
            one = [r for r in cases if r["index"] == i]
            allowed = {r["case"] for r in one if r["expected"] == "WRITE"}
            self.assertEqual(allowed, {"direct/allow","direct/allow2","direct/named","direct/named2",
                                      "red.txt/grant","blue.txt/grant","red.txt/restore","blue.txt/restore"})
            self.assertEqual(sum(r["expected"] == "SKIP" for r in one), 8)
