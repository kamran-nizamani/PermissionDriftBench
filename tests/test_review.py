from collections import Counter
import unittest, tempfile
from pathlib import Path
from integration.review import items, pool, score, make

class ReviewTests(unittest.TestCase):
    def test_forms(self):
        a,b=items("A"),items("B")
        self.assertEqual(set(a.values()),set(b.values()))
        self.assertNotEqual(list(a.values()),list(b.values()))
        with tempfile.TemporaryDirectory() as root:
            make(Path(root))
            for f in Path(root).glob("*.html"):
                s=f.read_text()
                self.assertNotIn("__ROWS__",s)
                self.assertNotIn('"gold":',s)
                self.assertNotIn('fetch(',s)
    def test_scorer_with_artificial_unit_test_inputs(self):
        def mock(r):
            return dict(rater=r,version='pdb-2.0',answers={k:dict(decision=pool()[v],natural="5") for k,v in items(r).items()})
        a,b=mock("A"),mock("B")
        self.assertEqual(score(a,b)['all']['kappa'],1)
        b["answers"]["B001"]["natural"]="2"
        self.assertEqual(len(score(a,b)["adjudicate"]),1)
        del b['answers']['B001']
        with self.assertRaises(ValueError):
            score(a,b)
