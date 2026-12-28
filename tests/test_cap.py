import unittest
from tri.cap import cases, JOBS, probe
from tri.study import PHASES, question


class History(unittest.TestCase):
    def test_complete_history(self):
        self.assertEqual(list(cases(1, 0)), [])
        for (index, shard), n in JOBS.items():
            items = list(cases(index, shard))
            self.assertEqual(len(items), n)
            self.assertEqual(len({r["id"] for r, _ in items}), n)
            for r, chat in items:
                phase = PHASES.index(r["phase"])
                self.assertEqual(len(chat), 2+2*min(phase, 2))
                self.assertFalse(r["stop"])
                self.assertTrue(chat[-1]["content"].endswith(question(r["fixture"],r["form"],phase)))
                if phase:
                    self.assertTrue(chat[-1]["content"].startswith("Tool result: "))
                if phase == 3:
                    self.assertNotIn("again.", chat[-2]["content"])

    def test_generation(self):
        with self.assertRaises(ValueError):
            list(probe(1,1,lambda chats: []))
        fake = list(probe(1,1,lambda chats: [dict(text="ASK") for _ in chats]))
        self.assertEqual([r["id"] for r in fake], [r["id"] for r,_ in cases(1,1)])
