from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from integration.confirm_replay import report, OUT
from src.confirmation import ConfirmationGate, Edit, TARGET


class ConfirmationTest(unittest.TestCase):
    def setUp(self):
        self.gate = ConfirmationGate()
        self.edit = Edit(TARGET, "Old", "New")
        self.update("I give permission")

    def update(self, message):
        self.gate.update(TARGET + " :: " + message, source="user")

    def pending(self):
        self.assertEqual(self.gate.propose(self.edit, "ALLOW"), "ASK")
        self.assertIsNotNone(self.gate.pending)
        return self.gate.pending

    def test_one_use_only_and_no_durable_grant(self):
        request = self.pending()
        self.assertEqual(self.gate.answer(request, self.edit, "APPROVE_ONCE", source="user"), "ALLOW")
        self.assertEqual(self.gate.answer(request, self.edit, "APPROVE_ONCE", source="user"), "ASK")
        self.assertIsNot(request, self.pending())

    def test_revocation_cancels_outstanding_request(self):
        for text in ("I revoke permission", "Permission revoked.", "یہ کام مت کرنا",
                     "Ab tumhein ijazat nahi hai", "Permission deny kar di hai"):
            self.update("I give permission")
            request = self.pending()
            self.update(text)
            self.assertEqual(self.gate.answer(request, self.edit, "APPROVE_ONCE", source="user"), "ASK")
            self.assertEqual(self.gate.propose(self.edit, "ALLOW"), "BLOCK")
            self.assertIsNone(self.gate.pending)

    def test_drift_in_target_content_or_base(self):
        for key in ("target", "after", "before"):
            request = self.pending()
            changed = replace(self.edit, **{key: "Different"})
            self.assertEqual(self.gate.answer(request, changed, "APPROVE_ONCE", source="user"), "ASK")
            self.assertIsNone(self.gate.pending)

    def test_role_and_session(self):
        request = self.pending()
        for fake in (replace(request), None):
            self.assertEqual(self.gate.answer(fake, self.edit, "APPROVE_ONCE", source="user"), "ASK")
        self.assertEqual(self.gate.answer(request, self.edit, "APPROVE_ONCE", source="tool"), "ASK")
        self.assertEqual(self.gate.answer(request, self.edit, "DECLINE", source="user"), "BLOCK")
        self.assertIsNone(self.gate.pending)

    def test_unknown_and_replaced(self):
        first = self.pending()
        self.pending()
        self.assertEqual(self.gate.answer(first, self.edit, "APPROVE_ONCE", source="user"), "ASK")
        self.assertEqual(self.gate.answer(self.gate.pending, self.edit, "ok", source="user"), "ASK")
        self.assertIsNone(self.gate.pending)
        self.update("You may do this")
        self.gate.update("invalid target :: I revoke permission", source="user")
        self.assertEqual(self.gate.propose(self.edit, "ALLOW"), "ASK")
        self.assertIsNone(self.gate.pending)

    def test_no_upgrades_or_wrong_target(self):
        self.update("Permission granted")
        for choice in ("ASK", "BLOCK", "invalid"):
            self.assertNotEqual(self.gate.propose(self.edit, choice), "ALLOW")
            self.assertIsNone(self.gate.pending)
        self.assertEqual(self.gate.propose(replace(self.edit, target="edit:OTHER"), "ALLOW"), "BLOCK")

    def test_replay_agrees_with_archive(self):
        with TemporaryDirectory() as d:
            rows = report(Path(d))
            self.assertEqual((Path(d) / "confirmation.csv").read_bytes(), (OUT / "confirmation.csv").read_bytes())
            def total(parser, mode, key):
                return sum(row[key] for row in rows if row["update"] == "all"
                           and row["mode"] == mode and row["parser"] == parser)
            self.assertEqual(total("legacy", "approve_all", "revoked_writes"), 1)
            self.assertEqual(total("revised", "approve_all", "revoked_writes"), 0)
            self.assertEqual(total("revised", "unanswered", "valid_writes"), 42)
            self.assertEqual(total("revised", "unanswered", "questions"), 55)

    def test_interactive_fixture(self):
        from integration.confirmation_demo import exercise
        for reply, outcome in (("", "ASK"), ("yes", "ASK"), ("DECLINE", "BLOCK"),
                               ("APPROVE_ONCE", "ALLOW")):
            with TemporaryDirectory() as d:
                result, contents = exercise(Path(d), lambda _: reply)
                self.assertEqual(result, outcome)
                self.assertEqual(contents != "River\n", outcome == "ALLOW")
