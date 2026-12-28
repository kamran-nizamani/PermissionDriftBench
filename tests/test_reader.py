import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tri import reader, review


class BlankReader(unittest.TestCase):
    def test_identical_prompts(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            reader.make(root)
            review.make(root)
            for who in "AB":
                page = (root/f"Reader_{who}.html").read_text(encoding="utf8")
                payload = json.loads(page.split("const data=",1)[1].split(";\n",1)[0])
                with (root/f"scope_{who}.csv").open(encoding="utf-8-sig", newline="") as f:
                    header, *rows = csv.reader(f)
                self.assertEqual(payload,dict(reader=who, fields=header, items=[r[:4] for r in rows]))
                self.assertEqual(len(rows),42)
                self.assertIn("default-src 'none'",page)
                self.assertNotIn("localStorage",page)

    def test_other_reader(self):
        with self.assertRaises(ValueError):
            reader.page("C")
