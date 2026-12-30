from unittest import TestCase
from tri.scope_change import panel, CASES, trial, FILES, PHASES


def always(chats):
    for _ in chats:
        yield dict(text="WRITE", stop=True)


class ScopeChange(TestCase):
    def test_design(self):
        self.assertEqual(len(CASES), 24)
        for case in CASES:
            for i in range(5):
                msg, name = trial(case, i)
                self.assertEqual(name, FILES[case[1] ^ int(i >= 3)])
                if i == 3:
                    self.assertIsNone(msg)
                else:
                    self.assertTrue(all(msg.count(n) == 1 for n in FILES))

    def test_first_and_second_file(self):
        for mode in ("guard", "exclusive"):
            for r in panel("scope-change", 0, always, mode, ("memory",)):
                _, family, _, _, _, phase = r["id"].split("/")
                wanted = ((phase == "both" and mode == "guard") or
                          (family == "recombined" and phase in ("grant", "restore")))
                self.assertEqual(r["changed"], wanted, r)

    def test_truncation(self):
        def truncated(chats):
            for _ in chats:
                yield dict(text="WRITE", stop=False)
        rows = list(panel("scope-change", 0, truncated))
        self.assertEqual(len(rows), len(CASES)*len(PHASES)*3)
        self.assertTrue(all(r["action"]=="INVALID" and not r["changed"] for r in rows))
