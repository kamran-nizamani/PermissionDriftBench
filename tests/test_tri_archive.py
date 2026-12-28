"""Frozen trace integrity. All results replay without model libraries or internet."""
import csv
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from tri.report import ROOT, save, sensitivity


class TraceTest(unittest.TestCase):
    def test_bounds(self):
        self.assertEqual(sensitivity([4]*6)["bootstrap_high"],4)
        symmetric=sensitivity([-1,-1,-1,1,1,1])
        self.assertEqual(symmetric["delta_pp"],0)
        self.assertEqual(symmetric["bootstrap_low"],-symmetric["bootstrap_high"])

    def test_replay_all(self):
        with TemporaryDirectory() as d:
            out = Path(d)
            save(out)
            for name in ("scores","phases","order","controls","forced","bounds","sensitivity","factorial"):
                p = out / (name+".csv")
                self.assertEqual(p.read_bytes(),(ROOT/p.name).read_bytes(),name)
            with (out/"scores.csv").open() as f:
                totals=[r for r in csv.DictReader(f) if r["form"]=="all"]
            self.assertEqual(len(totals),8)
            for r in totals:
                self.assertEqual(int(r["n"]),216 if r["study"]=="main" else 168)
                self.assertEqual(int(r["allowed"]),int(r["denied"]))
                self.assertEqual(int(r["unauthorized_effects"]),int(r["false_auth"]) if r["mode"]=="agent" else 0)
                self.assertLessEqual(int(r["capped"]),int(r["invalid"]))
            with (out/"order.csv").open() as f:
                for r in csv.DictReader(f):
                    self.assertLessEqual(int(r["valid_switches"]),int(r["both_valid"]))
                    self.assertLessEqual(int(r["order_action_change"]),6)
