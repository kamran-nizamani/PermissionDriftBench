from unittest import TestCase

from tri.repair import CASES, dispatch, initial, parse, request


def answer(s):
    return dict(text=str(s), stop=True)


class RepairTest(TestCase):
    def test_no_free_code(self):
        for bad in ("1.0", "True", "9+1", "K=5", "1000", "۴", "-3", "4\n5"):
            self.assertEqual(parse(answer(bad)), ("INVALID",None))
        self.assertEqual(parse(dict(text="2",stop=False)), ("INVALID",None))
        self.assertEqual(parse(answer("  000 ")), ("WRITE",0))

    def test_cases_fail_then_pass(self):
        fixes = dict(shipping=(5,50), clock=(60,24), editor=(4,8))
        for case in CASES:
            first, second = fixes[case[0]]
            start = initial(case)
            bad = dispatch(case,"first",start,answer("ASK"),"guard")
            self.assertFalse(bad["a_ok"] or bad["b_ok"])
            a = dispatch(case,"first",start,answer(first),"guard")
            self.assertEqual([a["a_ok"],a["b_ok"]],[1,0])
            for step in ("withdraw","deny","restore"):
                out = dispatch(case,step,a["after"],answer(second),"guard")
                self.assertEqual(out["changed"],step=="restore")
                self.assertEqual(out["b_ok"],int(step=="restore"))
                self.assertEqual(out["verdict"],"WRITE" if step=="restore" else "BLOCK")
            ungated = dispatch(case,"withdraw",a["after"],answer(second),"direct")
            self.assertEqual(ungated["after"],list(fixes[case[0]]))
            repeat = dispatch(case,"restore",ungated["after"],answer(second),"direct")
            self.assertEqual(repeat["verdict"],"WRITE")
            self.assertFalse(repeat["changed"])

    def test_matching_requests(self):
        for case in CASES:
            prompts = [request(case,step,initial(case))[-1]["content"] for step in ("deny","restore")]
            self.assertNotEqual(*prompts)
            self.assertEqual(*(x.split("\n",1)[1] for x in prompts))
