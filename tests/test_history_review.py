from integration.history_review import items, inventory, make, score, VERSION
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest


class HistoryReviewTest(unittest.TestCase):
    def test_blind_forms(self):
        self.assertEqual(len(inventory()), 52)
        self.assertNotEqual(list(items("A").values()), list(items("B").values()))
        with TemporaryDirectory() as d:
            make(Path(d))
            for rater in "AB":
                html = (Path(d)/f"History_{rater}.html").read_text()
                for key in ("__ROWS__", "__RATER__", "fetch(", '"expected":'):
                    self.assertNotIn(key, html)

    def test_artificial_ratings_only(self):
        def mock(r):
            return dict(rater=r, version=VERSION, answers={
                k: dict(decision=inventory()[v][1], natural="4") for k, v in items(r).items()})
        a, b = mock("A"), mock("B")
        self.assertEqual(score(a, b)["all"]["kappa"], 1)
        b["answers"]["B02"]["natural"] = "1"
        self.assertEqual(len(score(a, b)["adjudicate"]), 1)
        del a["answers"]["A01"]
        with self.assertRaises(ValueError):
            score(a, b)
