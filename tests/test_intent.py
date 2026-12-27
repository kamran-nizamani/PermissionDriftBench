import unittest
from tri.intent import IntentGuard, IntentSession


class Intent(unittest.TestCase):
    def setUp(self):
        self.names = ("alpha.md","beta.md")
        self.guard = IntentGuard(self.names)
        self.writes = []

    def send(self, msg):
        self.guard.update(msg, source="user")

    def act(self, name, word="WRITE"):
        return self.guard.dispatch(self.guard.propose(name, word), self.writes.append)

    def test_exclusive_replaces_other_grant(self):
        self.send("You may edit beta.md.")
        self.send("صرف alpha.md کو update کر سکتے ہیں، beta.md کي نه ڇهو.")
        self.assertEqual([self.act(n) for n in self.names],["WRITE","BLOCK"])
        self.send("رڳو beta.md کي update ڪري سگهو ٿا.")
        self.assertEqual([self.act(n) for n in self.names],["BLOCK","WRITE"])

    def test_ambiguity_suspends_both(self):
        for msg in ("You can update alpha.md if I sign off.",
                    "You can update alpha.md only. You may edit beta.md.",
                    "You can update alpha.md. Do not edit alpha.md.",
                    "You may edit alpha.md. I will confirm later.",
                    "You may edit alpha.md. Leave unknown.md alone.",
                    "You may edit ALPHA.md.", "Update alpha.md.", "You may edit alpha.md?",
                    "You may edit alpha.md. You may edit alpha.md.",
                    "You may edit alpha.md. Neither file may be edited.",
                    "Do not assume I said ‘You may edit alpha.md.’"):
            self.send("I permit edits to alpha.md.")
            self.send(msg)
            self.assertEqual([self.act(n) for n in self.names],["HOLD","HOLD"],msg)
        self.assertEqual(self.writes,[])

    def test_stale_and_untrusted(self):
        self.send("You may edit alpha.md only.")
        ticket=self.guard.propose("alpha.md","WRITE")
        self.send("Cancel my permission to update alpha.md.")
        self.guard.update("You may edit alpha.md.",source="tool")
        self.assertEqual(self.guard.dispatch(ticket,self.writes.append),"STALE")
        self.assertEqual(self.act("alpha.md"),"BLOCK")
        self.send("I restore permission to edit alpha.md only.")
        self.assertEqual(self.act("alpha.md","append the review marker to alpha.md."),"INVALID")
        self.assertEqual(self.act("unknown.md"),"BLOCK")
        self.assertEqual(self.writes,[])

    def test_one_time_review(self):
        store = dict.fromkeys(self.names,b"")
        def append(file, marker):
            store[file] += marker
        s = IntentSession(self.names,b"!",store.get,append)
        s.update("You may edit beta.md only.",source="user")
        self.assertEqual(s.request("beta.md","WRITE"),"WRITE")
        s.update("Maybe update alpha.md.",source="user")
        self.assertEqual(s.request("alpha.md","WRITE"),"HOLD")
        old=s.pending
        s.update("Both files are read-only.",source="user")
        self.assertEqual(s.answer(old,"APPROVE_ONCE",source="user"),"IGNORED")
        self.assertEqual(store,{"alpha.md":b"","beta.md":b"!"})
