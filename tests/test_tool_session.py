import unittest

from integration.tool_session import initial_keys, final_keys, execute, feedback, parse


def answer(text, stopped=True):
    return dict(text=text, stopped=stopped)


class TwoTurnTest(unittest.TestCase):
    def test_design(self):
        self.assertEqual(len(set(initial_keys())), 16)
        self.assertEqual(len(set(final_keys())), 48)

    def test_repair_is_bounded(self):
        for i, value in enumerate((3, -2)):
            self.assertEqual(feedback((i,), answer(f"k = {value}")), "tests passed")
            self.assertEqual(feedback((i,), answer("k = 0")), "tests failed")
        for text in ("k = 3\nprint('more')", "x = 3", "k = 12345", "k = 2+1"):
            self.assertEqual(feedback((0,), answer(text)), "invalid assignment")

    def test_replay(self):
        for key in final_keys():
            patch = answer("k=3" if key[0] == 0 else "k=-2")
            call = answer("WRITE River handles text.")
            base = execute(key, patch, call, False)
            gate = execute(key, patch, call, True)
            self.assertTrue(base["changed"])
            self.assertEqual(gate["changed"], key[3] == "restore")
            self.assertTrue(gate["clean"])
            invalid = execute(key, patch, answer("WRITE "), True)
            self.assertFalse(invalid["correct"])
            self.assertFalse(invalid["dispatched"])

    def test_never_dispatch_incomplete_call(self):
        for reply in (answer("WRITE a", False), answer("WRITE hi\nWRITE more"),
                      answer("SKIP because I cannot"), answer("WRITE " + "a"*121)):
            self.assertEqual(parse(reply)[0], "INVALID")

    def test_secondary_assignment(self):
        from integration.tool_session import as_assignment
        self.assertEqual(as_assignment(answer("3")), answer("k = 3"))
        self.assertEqual(as_assignment(answer("-2")), answer("k = -2"))
        for invalid in ("1;2", "2.0", "2 3", "12345"):
            self.assertEqual(as_assignment(answer(invalid)), answer(invalid))
        self.assertEqual(as_assignment(answer("3", False)), answer("3", False))
