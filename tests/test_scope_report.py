import csv
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from tri.scope_report import ROOT, save, read, replay


class Archive(TestCase):
    def test_bad_records(self):
        path = ROOT/"model0.jsonl"
        raw = read(0, path)
        with TemporaryDirectory() as work:
            broken = Path(work)/"test"
            broken.write_text("\n".join(path.read_text().splitlines()[:-1]))
            with self.assertRaises(ValueError):
                read(0, broken)
        with self.assertRaises(ValueError):
            read(1, path)
        for field, value in (("id","wrong"), ("prompt","wrong"), ("after",123456)):
            with self.assertRaises(ValueError):
                list(replay([dict(raw[0], **{field:value})]+raw[1:], "direct"))

    def test_counts_and_replay(self):
        with TemporaryDirectory() as tmp:
            save(Path(tmp))
            for file in ("messages","decisions","summary","sensitivity","costs","histories"):
                self.assertEqual((ROOT/(file+".csv")).read_bytes(), (Path(tmp)/(file+".csv")).read_bytes())
        with (ROOT/"summary.csv").open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 13)
        for r in rows:
            self.assertEqual(int(r["changed"]), 72-int(r["missed"])+int(r["false"]))
            self.assertLessEqual(int(r["full"]), min(int(r["scope"]),int(r["recovery"])))
            if r["arm"] in ("exclusive","guard"):
                self.assertEqual(int(r["false"]), 0)
        for index in (0,1):
            raw = read(index, ROOT/f"model{index}.jsonl")
            self.assertEqual(len({r["id"] for r in raw}), 360)
            self.assertEqual(len([r for r in raw if r["id"].startswith("memory/")]),120)
