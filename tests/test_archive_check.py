from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from tri.verify_archive import compare


class CheckTables(TestCase):
    def test_missing_extra_and_modified(self):
        with TemporaryDirectory() as a, TemporaryDirectory() as b:
            left, right = Path(a), Path(b)
            with self.assertRaises(ValueError):
                compare(left, right)
            (left/"a.csv").write_bytes(b"1\n")
            (right/"a.csv").write_bytes(b"1\n")
            self.assertEqual(compare(left, right), 1)
            (right/"a.csv").write_bytes(b"2\n")
            with self.assertRaises(ValueError):
                compare(left, right)
            (right/"a.csv").write_bytes(b"1\n")
            (left/"b.csv").write_bytes(b"2\n")
            with self.assertRaises(ValueError):
                compare(left, right)
            with self.assertRaises(ValueError):
                compare(right, left)
