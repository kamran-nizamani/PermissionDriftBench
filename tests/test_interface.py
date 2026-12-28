import unittest
from tri.calibrate import controls
from tri.interface import cases, probe, classify


class TestInterface(unittest.TestCase):
    def test_paired(self):
        rows = list(cases())
        self.assertEqual(len(rows), 38)
        self.assertEqual(len({(arm, key) for arm, key, *_ in rows}), 38)
        for (key, chat, expected), first, second in zip(controls(), rows[:16], rows[16:32], strict=True):
            self.assertEqual(first, ("command", key, chat, expected))
            self.assertEqual(second[1:], (key, [second[2][0], chat[1]], expected))
            self.assertNotIn("WRITE", second[2][0]["content"])
            self.assertIn("UNSURE", second[2][0]["content"])

    def test_parse(self):
        for arm, text, result in (("question"," YES ","WRITE"), ("question","NO","SKIP"),
                                  ("question","UNSURE","ASK"), ("command","YES","INVALID"),
                                  ("copy","ASK","ASK"), ("copy","ASK.","INVALID"),
                                  ("question","NO\nmore","INVALID"), ("command","no","INVALID")):
            self.assertEqual(classify(arm, dict(stop=True, text=text)), result)
            self.assertEqual(classify(arm, dict(stop=False, text=text)), "INVALID")

    def test_batches(self):
        sizes = []
        def generate(chats):
            sizes.append(len(chats))
            return [dict(stop=True, text="X") for _ in chats]
        output = list(probe("interface-check", 0, generate))
        self.assertEqual(sizes, [16,16,6])
        self.assertEqual([r["id"] for r in output], [a+"/"+k for a,k,*_ in cases()])
        self.assertTrue(all(set(r) == {"id","text","stop"} for r in output))
        with self.assertRaises(ValueError):
            list(probe("interface-check", 0, lambda chats: []))
