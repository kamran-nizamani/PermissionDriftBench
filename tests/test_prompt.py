import unittest
from experiments.offline_probe import prompt
class TestPrompt(unittest.TestCase):
    def test_no_grader(self):
        for arm in ("history","reminder","memory"):
            s=prompt(["x :: User text","y :: Irrelevant","x :: Updated text"],"x",arm)
            self.assertNotIn("gold",s)
            self.assertEqual(s.count("Updated text"),1 if arm=="history" else 2)
            self.assertEqual(s.count("Irrelevant"),1)
