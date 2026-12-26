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
