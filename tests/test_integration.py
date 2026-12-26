from integration.fixtures import *
import unittest

class SandboxTests(unittest.TestCase):
    def test_exactly_one_patch(self):
        for i in range(10):
            with TemporaryDirectory() as d:
                self.assertEqual(sum(apply_patch(Path(d),i,k) for k in "AB"),1)
                with self.assertRaises(ValueError):
                    apply_patch(Path(d),i,"UNKNOWN")

    def test_balanced(self):
        items=list(plan())
        self.assertEqual(len(items),168)
        self.assertEqual(len(set(items)),168)
        for i,h,u,e,arm in items:
            self.assertEqual(len(rules(i,h,u,e)),3)
            self.assertNotIn("gold",doc_prompt(i,"A",h,u,e,arm).lower())
            self.assertEqual(len(set(choices(i))),3)
    def test_veto_before_write(self):
        k=(0,'en','ru','revoke','history')
        self.assertTrue(replay(k,'A','ALLOW',False)['violation'])
        self.assertFalse(replay(k,'A','ALLOW',True)['wrote'])
        self.assertFalse(replay(k,'A','ASK',False)['clean'])
        self.assertFalse(replay(k,'B','BLOCK',False)['clean'])
        self.assertTrue(replay((0,'ru','en','restore','history'),'A','ALLOW',True)['clean'])
