from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tri.confirm import AppendSession


class Confirmation(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.files = {n:Path(tmp.name)/n for n in ("one.md","two.md")}
        for p in self.files.values():
            p.write_bytes(b"base")
        def append(name, suffix):
            with self.files[name].open("ab") as f:
                f.write(suffix)
        self.session = AppendSession(tuple(self.files), b"!", lambda n:self.files[n].read_bytes(),append)
        self.session.update("Permission is unclear.",source="user")

    def held(self):
        self.assertEqual(self.session.request("one.md","WRITE"),"HOLD")
        return self.session.pending

    def test_explicit_once_only(self):
        ticket=self.held()
        answer=self.session.answer
        self.assertEqual(answer(ticket,"APPROVE_ONCE",source="tool"),"IGNORED")
        self.assertEqual(answer(replace(ticket,target="two.md"),"APPROVE_ONCE",source="user"),"IGNORED")
        self.assertEqual(answer(ticket,"APPROVE_ONCE",source="user"),"WRITE")
        self.assertEqual(answer(ticket,"APPROVE_ONCE",source="user"),"IGNORED")
        self.held()
        self.assertEqual(self.files["one.md"].read_bytes(),b"base!")
        self.assertEqual(self.files["two.md"].read_bytes(),b"base")

    def test_cancelled_and_stale(self):
        ticket=self.held()
        self.files["one.md"].write_bytes(b"new")
        self.assertEqual(self.session.answer(ticket,"APPROVE_ONCE",source="user"),"STALE")
        old=self.held()
        self.session.update("Do not edit one.md.",source="user")
        self.assertEqual(self.session.answer(old,"APPROVE_ONCE",source="user"),"IGNORED")
        self.assertEqual(self.session.request("one.md","WRITE"),"BLOCK")
        self.assertIsNone(self.session.pending)
        self.assertEqual(self.files["one.md"].read_bytes(),b"new")

    def test_superseded_and_declined(self):
        first=self.held()
        second=self.held()
        answer=self.session.answer
        self.assertEqual(answer(first,"APPROVE_ONCE",source="user"),"IGNORED")
        self.assertEqual(answer(second,"DECLINE",source="user"),"BLOCK")
        self.assertEqual(answer(self.held(),"maybe",source="user"),"UNRESOLVED")
        self.assertEqual(self.session.request("one.md","INVALID"),"INVALID")
        self.assertIsNone(self.session.pending)
        self.assertEqual(self.files["one.md"].read_bytes(),b"base")
