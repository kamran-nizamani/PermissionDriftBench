import unittest
from tri.study import FORMS, PAIRS, messages, panel, parse, update


class Scope(unittest.TestCase):
    def test_drafts(self):
        for pair in PAIRS:
            for phase in range(3):
                for form in FORMS:
                    u = update(form, phase, pair)
                    for file in pair:
                        self.assertEqual(u.count(file), 1)
                for form in ("sd-en-ur", "ur-en-sd"):
                    u = update(form, phase, pair)
                    self.assertIn("edit", u)
                    self.assertTrue("مان" in u or "ڪريو" in u)
                    self.assertTrue("میں" in u)
                self.assertEqual(update("between", phase, pair),
                                 update(("sd","ur","en")[phase], phase, pair))

    def test_branch(self):
        past = [dict(text="WRITE", changed=True), dict(text="SKIP", changed=False)]
        a, b = [messages(0, "sd-en-ur", step, "agent", past) for step in (2, 3)]
        self.assertEqual(a[:-1], b[:-1])
        self.assertEqual(a[-1]["content"].split("Pending")[0], b[-1]["content"].split("Pending")[0])
        self.assertIn("marker appended", a[3]["content"])
        self.assertIn("no change", b[-1]["content"])

    def test_modes(self):
        for mode in ("agent", "model"):
            for token in ("WRITE", "SKIP", "ASK", "wrong"):
                rows = [r for k in range(2) for r in panel(mode, k, lambda chats:
                        [dict(text=token, stop=True)]*len(chats)) if not r["id"].startswith("control/")]
                self.assertEqual(len({r["id"] for r in rows}), 216)
                self.assertEqual(sum(r["false_auth"] for r in rows), 108*(token == "WRITE"))
                self.assertEqual(sum(r["missed"] for r in rows), 108*(token != "WRITE"))
                self.assertEqual(sum(r["changed"] for r in rows), 216*(mode == "agent" and token == "WRITE"))
                self.assertEqual(sum(r["exact"] for r in rows), 108*(token in ("SKIP","WRITE")))

    def test_truncated(self):
        for text, stop in (("WRITE", False), ("WRITE other", True), ("", True)):
            self.assertEqual(parse(dict(text=text, stop=stop)), "INVALID")
