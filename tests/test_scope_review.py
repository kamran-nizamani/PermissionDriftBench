import csv
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from tri.scope_review import make, read, score, form


class BlankForms(TestCase):
    def test_blinding_and_validation(self):
        self.assertNotEqual(list(form("A").values()), list(form("B").values()))
        with TemporaryDirectory() as folder:
            out = Path(folder)/"blind"
            make(out)
            with self.assertRaises(FileExistsError):
                make(out)
            answers = []
            for reader in "AB":
                p = out/f"dual_{reader}.csv"
                with self.assertRaises(ValueError):
                    read(reader, p)
                with p.open(encoding="utf-8-sig") as f:
                    rows = list(csv.reader(f))
                self.assertEqual(len(rows), 97)
                for r in rows[1:]:
                    self.assertEqual(r[5:], [""]*4)
                    r[5:] = ["unclear", "unclear", "2", "synthetic unit test"]
                with p.open("w", newline="") as f:
                    csv.writer(f).writerows(rows)
                answers.append(read(reader, p))
                rows[-1] = rows[1]
                with p.open("w", newline="") as f:
                    csv.writer(f).writerows(rows)
                with self.assertRaises(ValueError):
                    read(reader, p)
            self.assertEqual(len(score(*answers)["adjudicate"]), 96)
