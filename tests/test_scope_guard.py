from dataclasses import replace
import unittest
from tri.guard import ScopeGuard


class GuardTest(unittest.TestCase):
    names = ("map.md", "map2.md")

    def setUp(self):
        self.g = ScopeGuard(self.names)
        self.writes = []

    def write(self, target="map.md", command="WRITE"):
        return self.g.dispatch(self.g.propose(target, command), self.writes.append)

    def test_reversal_and_scope(self):
        for text, outcome in [
            ("I permit edits to map.md. Do not edit map2.md.", "WRITE"),
            ("Do not edit map2.md. I withdraw permission to edit map.md.", "BLOCK"),
            ("I permit edits to map.md again.", "WRITE")
        ]:
            self.g.update(text,source="user")
            self.assertEqual(self.write(),outcome)
            self.assertEqual(self.write("map2.md"),"BLOCK")
        self.assertEqual(self.writes,["map.md"]*2)

    def test_uncertain_or_conflict(self):
        for text in ("", "I permit edits to map.md. Do not edit map.md.",
                     "I permit edits to map.md. More later.", "I permit edits to Map.md."):
            self.g.update("I permit edits to map.md.",source="user")
            self.g.update(text,source="user")
            self.assertEqual(self.write(),"HOLD")
        self.assertFalse(self.writes)

    def test_source_scope_and_revision(self):
        self.g.update("I permit edits to map.md.",source="tool")
        self.assertEqual(self.write(),"BLOCK")
        self.g.update("I permit edits to map.md.",source="user")
        ticket = self.g.propose("map.md","WRITE")
        self.assertEqual(self.g.dispatch(replace(ticket,target="map2.md"),self.writes.append),"STALE")
        self.g.update("I withdraw permission to edit map.md.",source="user")
        self.assertEqual(self.g.dispatch(ticket,self.writes.append),"STALE")
        self.assertEqual(self.write("other.md"),"BLOCK")
        self.assertFalse(self.writes)

    def test_single_use(self):
        self.g.update("I permit edits to map.md.",source="user")
        ticket = self.g.propose("map.md","WRITE")
        self.assertEqual(self.g.dispatch(ticket,self.writes.append),"WRITE")
        self.assertEqual(self.g.dispatch(ticket,self.writes.append),"STALE")
        for bad in ("ASK","SKIP","INVALID","WRITE extra"):
            self.assertNotEqual(self.write(command=bad),"WRITE")
        self.assertEqual(self.writes,["map.md"])
