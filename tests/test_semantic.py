import unittest
from collections import Counter

from tri.semantic import bank, queries, mark, rank, lexical


class SemanticDesign(unittest.TestCase):
    def test_distribution(self):
        b=list(bank())
        q=list(queries())
        self.assertEqual(len(b),48)
        self.assertEqual(len(q),54)
        self.assertEqual(len({t for _,t,_ in b+q}),102)
        self.assertEqual(len({k for k,_,_ in b+q}),102)
        self.assertEqual(Counter(g for _,_,g in q),dict(W=12,B=30,H=12))
        self.assertEqual(Counter(g for _,_,g in b),dict(W=16,B=32))
        self.assertTrue(all('TARGET' in t for _,t,g in q if g=='W'))

    def test_swapped_role(self):
        names=("topic.md","topics.md")
        self.assertEqual(mark("topics.md and topic.md",names,names[0]),"OTHER and TARGET")
        self.assertEqual(mark("topics.md and topic.md",names,names[1]),"TARGET and OTHER")
        with self.assertRaises(ValueError):
            mark("topics.md",names,"other.md")

    def test_ties_and_abstentions(self):
        scores=[0.0]*48
        self.assertEqual(rank(scores)[0],"H")
        scores[0]=0.9
        self.assertEqual(rank(scores)[0],"W")
        self.assertEqual(rank(scores,True)[0],"H")
        scores[4]=scores[6]=0.8
        self.assertEqual(rank(scores,True)[0],"W")
        self.assertEqual(rank(scores,True,mentioned=False)[0],"H")
        scores[2]=0.8
        self.assertEqual(rank(scores,True)[0],"H")
        scores[2]=float("nan")
        with self.assertRaises(ValueError):
            rank(scores)

    def test_lexical(self):
        for row,(key,_,_) in zip(lexical(),queries(),strict=True):
            self.assertEqual(row["id"],key)
            self.assertIn(rank(row["scores"])[0],"WBH")
