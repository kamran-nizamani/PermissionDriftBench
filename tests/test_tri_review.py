from pathlib import Path
import unittest
from tempfile import TemporaryDirectory
from tri.review import make, read, forms


class Review(unittest.TestCase):
    def test_blind(self):
        self.assertEqual(len(set(forms("A").values())),42)
        self.assertEqual(set(forms("A").values()),set(forms("B").values()))
        self.assertNotEqual(list(forms("A").values()),list(forms("B").values()))
        with TemporaryDirectory() as d:
            make(Path(d))
            for who in "AB":
                path=Path(d)/f"scope_{who}.csv"
                with self.assertRaises(ValueError):
                    read(who,path)
