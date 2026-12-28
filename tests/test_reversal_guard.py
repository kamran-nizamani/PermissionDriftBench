import unittest
from tri.intent import IntentGuard
from tri.reversal_guard import ReversalGuard
from tri.semantic import PAIRS, NAMES


class Reversals(unittest.TestCase):
    def test_prior_development_contrasts(self):
        for pairs in PAIRS.values():
            for yes, no in pairs:
                guard = ReversalGuard(NAMES)
                for text, expected in [(yes, "WRITE"), (no, "BLOCK"), (yes, "WRITE")]:
                    guard.update(text.format(a=NAMES[0], b=NAMES[1]), source="user")
                    called = []
                    for name, decision in zip(NAMES, (expected, "BLOCK")):
                        p = guard.propose(name, "WRITE")
                        self.assertEqual(guard.dispatch(p, called.append), decision)
                    self.assertEqual(called, [NAMES[0]] if expected == "WRITE" else [])

    def test_ambiguity_and_provenance(self):
        guard = ReversalGuard(NAMES)
        msg = "Editing first.md is allowed."
        self.assertEqual(IntentGuard(NAMES).extractor.read(msg), {})
        guard.update(msg, source="tool")
        self.assertEqual(guard.state[NAMES[0]], "deny")
        for text in (msg + " Editing first.md is not allowed.", msg + " If approved.",
                     '"' + msg + '"', msg.replace("first.md", "firstXmd"), msg[:-1]+"?"):
            guard.update(msg, source="user")
            stale = guard.propose(NAMES[0], "WRITE")
            guard.update(text, source="user")
            self.assertEqual(guard.dispatch(stale, self.fail), "STALE")
            self.assertEqual(guard.dispatch(guard.propose(NAMES[0], "WRITE"), self.fail), "HOLD")
