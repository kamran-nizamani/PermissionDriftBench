import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from tri.reversal_transfer import data, inputs
from tri.reversal_transfer_report import ROOT, tables, read_scores, save


class TransferTests(unittest.TestCase):
    def test_archive(self):
        self.assertEqual(len(data()), 96)
        self.assertEqual(len(dict(inputs())), 48)
        lines = (ROOT / "e5.jsonl").read_text().splitlines()
        with TemporaryDirectory() as tmp:
            p = Path(tmp)/"scores"
            for changed in (lines[:-1], [lines[0], *reversed(lines[1:])],
                            [json.dumps(dict(json.loads(lines[0]), corpus="bad")), *lines[1:]],
                            [*lines[:-1], json.dumps(dict(json.loads(lines[-1]), scores=[0]*47))]):
                p.write_text("\n".join(changed))
                with self.assertRaises(ValueError):
                    read_scores(p)

    def test_methods_and_effects(self):
        t = tables(ROOT/"e5.jsonl")
        self.assertEqual(len(t["decisions"]), 240)
        self.assertEqual(len(t["pairs"]), 30)
        self.assertEqual(len(t["summary"]), 15)
        for row in t["decisions"]:
            if row["method"].endswith("Guard"):
                self.assertEqual(row["after"]-row["before"], 9 if row["guess"]=="W" else 0)
            else:
                self.assertEqual((row["dispatch"], row["before"], row["after"]), ("offline","",""))
        for row in t["summary"]:
            self.assertLessEqual(row["complete"], row["reversals"])
            self.assertEqual(row["grants"], row["true_yes"]+row["missed"])
            self.assertEqual(row["n"], row["grants"]+row["denied"]+row["review"])
            self.assertEqual(row["n"], 12 if row["family"]=="unclear" else 18)
        for pair in t["pairs"]:
            self.assertEqual(pair["reversal"], int(pair["target"][1:] == "BW"))
            self.assertEqual(pair["full"], int((pair["target"], pair["sibling"]) == ("WBW","BBB")))

    def test_offline_replay(self):
        with TemporaryDirectory() as tmp:
            save(Path(tmp))
            for name in ("decisions.csv", "pairs.csv", "summary.csv"):
                self.assertEqual((ROOT/name).read_bytes(), (Path(tmp)/name).read_bytes())
