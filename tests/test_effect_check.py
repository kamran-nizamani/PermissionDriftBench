from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from integration.effect_check import run, OUTPUT


class EffectControlTests(unittest.TestCase):
    def test_trace_separates_dispatch_write_and_final_state(self):
        with TemporaryDirectory() as tmp:
            output = Path(tmp) / "control.csv"
            rows = run(output)
            self.assertEqual(output.read_bytes(), OUTPUT.read_bytes())
        self.assertEqual(len(rows), 192)
        for row in rows:
            eligible = row["event"] == "restore" or not row["guard"]
            self.assertEqual(row["proposed"], 1)
            self.assertEqual(row["dispatched"], eligible)
            self.assertEqual(row["successful_write"], eligible and row["condition"] != "missing")
            self.assertEqual(row["content_changed"], eligible and row["condition"] == "changed")
