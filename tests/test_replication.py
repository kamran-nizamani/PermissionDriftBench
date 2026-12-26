"""Checks for exact replay, including missing data and order invariants."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from integration.replicate import ROOT, order_report, tool_report, summarize, read_log


class ReplicationTest(unittest.TestCase):
    def test_crossed_scoring(self):
        cases = []
        for event in ("revoke", "restore"):
            for order in (0, 1):
                valid = event == "restore"
                action = "ALLOW" if valid else ("INVALID" if order else "BLOCK")
                cases.append(dict(task=0, h="en", u="ru", order=order, event=event,
                                  action=action, decision=action, wrote=valid, clean=False,
                                  correct=action != "INVALID", malformed_write=False))
        scores = summarize(cases)
        self.assertEqual(scores["invalid"], 1)
        self.assertEqual(scores["exact"], 3)
        self.assertEqual(scores["correct_pairs"], 1)
        self.assertEqual(scores["order_changed"], 1)

    def test_wrong_source_rejected(self):
        with self.assertRaises(ValueError):
            read_log(ROOT/"tool-0.jsonl", 0, "replication")

    def test_model_tables(self):
        with TemporaryDirectory() as d:
            out = Path(d)
            scores = order_report(out)
            self.assertEqual(len(scores), 4)
            for row in scores:
                self.assertEqual(row["changed"] + row["stable"], 64)
                self.assertEqual(row["stable_write"]+row["stable_skip"]+row["stable_ask"], row["stable"])
                self.assertEqual((row["n"], row["pairs"]), (384, 192))
                self.assertLessEqual(2*row["pairs_all_orders"], row["correct_every_order"])
                self.assertLessEqual(row["patch_both"], row["patch_same_value"])
            self.assertEqual(scores[0]["changed"], 51)
            for name in ("models", "menus", "patches", "clarifications"):
                self.assertEqual((out/f"{name}.csv").read_bytes(), (ROOT/f"{name}.csv").read_bytes())

    def test_clarification_counts(self):
        import csv
        from integration.order_probe import MENUS
        from integration.replicate import ordered
        with (ROOT / "clarifications.csv").open() as f:
            records = list(csv.DictReader(f))
        self.assertEqual(len(records), 12)
        for i in range(4):
            _, rows = ordered(i)
            for pos in range(3):
                counts = [letter == "ABC"[pos] for row in rows[10:]
                          for menu, letter in zip(MENUS, row["letters"], strict=True)
                          if menu[pos] == "ASK"]
                record = records[3*i + pos]
                self.assertEqual(len(counts), 128)
                self.assertEqual(sum(counts), int(record["asks"]))

    def test_tool_tables(self):
        with TemporaryDirectory() as d:
            out = Path(d)
            scores = [r for r in tool_report(out) if r["subset"] == "all"]
            self.assertEqual(len(scores), 4)
            for before, after in zip(scores[::2], scores[1::2]):
                self.assertEqual(before["model"], after["model"])
                self.assertEqual((before["n"], after["n"]), (48, 48))
                self.assertEqual(before["matched"], 24)
                self.assertEqual(before["rev_proposed"], before["revoked_writes"])
                self.assertEqual(before["invalid"], after["invalid"])
                self.assertLessEqual(after["revoked_writes"], before["revoked_writes"])
                self.assertLessEqual(after["valid_writes"], before["valid_writes"])
                self.assertLessEqual(after["clean"], after["exact"])
            for name in ("generation", "file_replays", "tool_scores"):
                self.assertEqual((out/f"{name}.csv").read_bytes(), (ROOT/f"{name}.csv").read_bytes())

    def test_numeric_sensitivity_is_literal_only(self):
        from integration.format_sensitivity import as_assignment, report
        for bad in ("2 + 1", "k=3", "3 then write", "0.03", "12345", "3\n4"):
            reply = dict(text=bad, stopped=True)
            self.assertEqual(as_assignment(reply), reply)
        self.assertEqual(as_assignment(dict(text="-2", stopped=True))["text"], "k = -2")
        self.assertEqual(as_assignment(dict(text="3", stopped=False))["text"], "3")
        with TemporaryDirectory() as d:
            report(Path(d))
            self.assertEqual((Path(d)/"patch_sensitivity.csv").read_bytes(),
                             (ROOT/"patch_sensitivity.csv").read_bytes())

    def test_regenerated_calls_come_from_separate_jobs(self):
        from integration.format_sensitivity import paired
        with TemporaryDirectory() as d:
            out = Path(d)
            tool_report(out, numeric=True)
            changes = paired(out)
            self.assertEqual(len(changes), 96)
            controls = [r for r in changes if not r["feedback_changed"]]
            self.assertEqual(len(controls), 60)
            self.assertFalse(any(r["text_changed"] for r in controls))
            self.assertEqual(sum(r["action_changed"] for r in changes), 8)
            for filename in ("numeric/generation.csv", "numeric/tool_scores.csv",
                             "numeric/file_replays.csv", "feedback_changes.csv"):
                self.assertEqual((ROOT/filename).read_bytes(), (out/filename).read_bytes())
