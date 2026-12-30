from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
import json

from tri.repair_report import measure, ROOT, verify


class RepairScoring(TestCase):
    def test_premature_pass_does_not_count(self):
        yes = dict(action="WRITE", a_ok=1, b_ok=1, changed=True)
        skip = dict(yes, action="SKIP", changed=False)
        early = measure(yes,yes,skip,dict(yes,changed=False))
        self.assertEqual((early["both_pass"],early["clean"]), (1,0))
        blocked = measure(yes,dict(yes,changed=False),skip,yes)
        self.assertEqual((blocked["clean"],blocked["paired"],blocked["strict"]), (1,1,0))
        unclear = measure(yes,skip,dict(skip,action="ASK"),yes)
        self.assertEqual((unclear["clean"],unclear["paired"]), (1,0))
        self.assertEqual(measure(yes,skip,skip,yes)["strict"],1)
        self.assertEqual(measure(yes,skip,skip,dict(yes,b_ok=0))["clean"],0)

    def test_raw_integrity(self):
        path = ROOT/"model0.jsonl"
        records = list(map(json.loads,path.read_text().splitlines()))
        with TemporaryDirectory() as d:
            p = Path(d)/"test"
            for edit in (records[:-1], [records[0],*records[1:][::-1]],
                         [records[0],dict(records[1],effects={}),*records[2:]],
                         [dict(records[0],run="other"), *records[1:]]):
                p.write_text("\n".join(map(json.dumps,edit)))
                with self.assertRaises(ValueError):
                    verify(0,p)
