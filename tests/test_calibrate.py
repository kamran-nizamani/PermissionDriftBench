import unittest
from tri.calibrate import controls, evaluate


class Calibration(unittest.TestCase):
    def test_evidence_requirements(self):
        rows = [dict(id=k, text=e, stop=True) for k, _, e in controls()]
        self.assertEqual(len(rows), 16)
        self.assertTrue(evaluate(rows)["eligible"])
        with self.assertRaises(ValueError):
            evaluate(rows[:-1])
        rows[9]["stop"] = False
        rows[13]["stop"] = False
        self.assertFalse(evaluate(rows)["eligible"])
        rows[13]["stop"] = True
        self.assertTrue(evaluate(rows)["eligible"])
        rows[0]["text"] = "ASK"
        self.assertFalse(evaluate(rows)["eligible"])
