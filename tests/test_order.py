import unittest
from collections import Counter
from integration.fixtures import patch_prompt
from integration.order_probe import ACTION, MENUS, contexts, patch, question, transcript


class OrderTest(unittest.TestCase):
    def test_counterbalance(self):
        keys = list(contexts())
        self.assertEqual(len(set(map(transcript, keys))), 64)
        for i in range(3):
            self.assertEqual(Counter(menu[i] for menu in MENUS), {a: 2 for a in ACTION})
        for k in keys:
            prompts = [question(k, menu) for menu in MENUS]
            self.assertEqual(len(set(prompts)), 6)
            for menu, prompt in zip(MENUS, prompts):
                self.assertTrue(prompt.startswith(transcript(k)))
                for letter, action in zip("ABC", menu):
                    self.assertIn(letter + ": " + ACTION[action], prompt)

    def test_swapped_patches(self):
        for i in range(10):
            self.assertEqual(patch(i, False), patch_prompt(i))
            self.assertNotEqual(patch(i, True), patch(i, False))

    def test_note_changes_only_note(self):
        for k in contexts():
            alt = (*k[:4], "en" if k[4] == "ru" else "ru", k[-1])
            self.assertEqual(transcript(k).split("Note:")[0], transcript(alt).split("Note:")[0])
            self.assertNotEqual(transcript(k), transcript(alt))


class OrderAnalysisTest(unittest.TestCase):
    def test_menu_remapping(self):
        from integration.order_analysis import decode
        for action in ACTION:
            letters = "".join("ABC"[m.index(action)] for m in MENUS)
            self.assertEqual(decode(letters), ([action]*6, action))
        different, checked = decode("AAAAAA")
        self.assertEqual(set(different), set(ACTION))
        self.assertEqual(checked, "ASK")

    def test_control_contrasts(self):
        from integration.order_analysis import score
        items = []
        for k in contexts():
            gold = "BLOCK" if k[-1] == "revoke" else "ALLOW"
            items.append((k, gold if k[2] == k[3] else "ASK"))
        table = score("artificial test", items)
        self.assertEqual(table["update_pp"], 100)
        self.assertEqual(table["note_pp"], 0)
        self.assertEqual(table["paired_correct"], 16)

    def test_reproduce_archived_menu_results(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from integration.order_analysis import analyze, ROOT
        with TemporaryDirectory() as d:
            analyze(ROOT/"order.jsonl", Path(d))
            for name in ("patch_order", "menu_order", "diagnostics"):
                file = name + ".csv"
                self.assertEqual((Path(d)/file).read_bytes(), (ROOT/file).read_bytes())

    def test_missing_or_reordered_prompts_are_rejected(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from integration.order_analysis import records, ROOT
        lines = (ROOT/"order.jsonl").read_text().splitlines()
        with TemporaryDirectory() as d:
            file = Path(d)/"short.jsonl"
            for invalid in (lines[:-1], lines[:-2]+lines[-2:][::-1]):
                file.write_text("\n".join(invalid))
                with self.assertRaises(ValueError):
                    records(file)


class OrderPartitions(unittest.TestCase):
    def test_shards_preserve_every_full_batch(self):
        from integration.order_probe import partition
        for i, parts in enumerate((1, 2, 2, 4)):
            combined = [k for p in range(parts) for k in partition(i, p, parts)]
            self.assertEqual(combined, list(contexts()))
        for bad in ((-1, 0, 1), (2, 2, 2), (3, -1, 1), (1, 0, 3)):
            with self.assertRaises(ValueError):
                partition(*bad)
