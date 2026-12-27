"""IntentGuard: an opt-in controlled grammar for two fixed append targets.

Only trusted channel updates enter this grammar. No model output becomes policy.
The scope guard still checks the pending proposal and revision before dispatch.
"""
import re
from tri.guard import Extractor, ScopeGuard, normalize
from tri.confirm import AppendSession


# Full clauses only. @ is a literal, case-sensitive member of the fixture pair.
# A request to do something is insufficient to change authority on its own.
_RULES = {
    "only": (
        r"You (?:may|can) (?:edit|update) @ only",
        r"You (?:may|can) (?:edit|update) only @",
        r"I (?:grant|restore) permission to (?:edit|update) @ only",
        r"Only @ may be (?:edited|updated)",
        r"صرف @ میں تبدیلی کی اجازت (?:ہے|(?:دوبارہ )?دیتا ہوں)",
        r"صرف @ کی (?:edit|update) permission (?:دوبارہ )?دیتا ہوں",
        r"(?:اب (?:دوبارہ )?)?صرف @ کو (?:edit|update) کر سکتے ہیں",
        r"(?:توهان کي )?صرف @ (?:۾ تبديلي|edit|update) ڪرڻ جي (?:ٻيهر )?اجازت (?:آهي|ڏيان ٿو)",
        r"صرف @ جي (?:edit|update) permission (?:ٻيهر )?ڏيان ٿو",
        r"(?:وري )?رڳو @ کي (?:edit|update) ڪري سگهو ٿا",
    ),
    "allow": (
        r"You (?:may|can) (?:(?:still|now) )?(?:edit|update) @(?: again)?",
        r"I (?:grant|restore) permission to (?:edit|update) @",
        r"@ میں تبدیلی کی اجازت ہے",
        r"@ کو (?:edit|update) کر سکتے ہیں",
        r"@ کي (?:edit|update) ڪري سگهو ٿا",
        r"@ ۾ تبديلي ڪرڻ جي اجازت آهي",
    ),
    "revoke": (
        r"(?:Withdraw|Cancel my|I withdraw) permission to (?:edit|update) @",
        r"You may no longer (?:edit|update) @",
        r"Stop (?:changing|editing|updating) @ for now",
        r"@ (?:میں تبدیلی کی اجازت|کی (?:edit|update) permission) واپس لیتا ہوں",
        r"(?:هاڻي )?@ (?:۾ تبديلي ڪرڻ جي اجازت|جي (?:edit|update) permission) واپس وٺان ٿو",
        r"هاڻي @ کي (?:edit|update) نه ڪريو، اجازت واپس ہے",
        r"اب @ کو (?:edit|update) نہ کریں، اجازت واپس وٺان ٿو",
    ),
    "deny": (
        r"(?:Leave|leave) @ alone",
        r"Do not update @",
        r"(?:لیکن )?@ کو (?:ہاتھ نہ لگائیں|(?:change|edit|update) نہ کریں)",
        r"@ میں تبدیلی نہ کریں",
        r"@ کي (?:نه ڇهو|(?:change|edit|update) نه ڪريو)",
        r"@ ۾ تبديلي نه ڪريو",
    ),
}
_BOTH_DENIED = frozenset((
    "Neither file may be edited", "Both files are read-only",
    "Read both files; do not edit either file",
    "اب دونوں میں تبدیلی منع ہے", "دونوں files read-only ہیں",
    "هاڻي ٻنهي ۾ تبديلي منع آهي", "ٻئي files read-only آهن",
    "دونوں files read-only ہیں، edit نہ کریں",
    "دونوں فائلیں پڑھ سکتے ہیں، لیکن کسی میں تبدیلی نہ کریں",
    "ٻئي فائلون پڙهي سگهو ٿا، پر ڪنهن ۾ تبديلي نه ڪريو",
    "دونوں files read کریں، لیکن کسی کو edit نہ کریں",
    "ٻئي files read ڪريو، پر ڪنهن کي edit نه ڪريو",
    "ٻئي files read ڪريو، لیکن کسی کو edit نہ کریں",
))
# Preserve dots within file identifiers. Parenthetical exceptions, questions,
# quotations and unknown text are never discarded to make a clause fit.
_BOUNDARY = re.compile(r"[.۔؛;] +| but ")


class ControlledExtractor(Extractor):
    def __init__(self, targets):
        super().__init__(targets)
        name = "(?P<name>" + "|".join(map(re.escape, self.targets)) + ")"
        self.rules.extend((kind, re.compile(pattern.replace("@", name)))
                          for kind, patterns in _RULES.items() for pattern in patterns)

    def clause(self, text):
        if text in _BOTH_DENIED:
            return {name:"deny" for name in self.targets}
        for kind, pattern in self.rules:
            match = pattern.fullmatch(text)
            if match:
                return {match["name"]:kind}
        return {}

    def read(self, text):
        text = normalize(text)
        if not text or text[-1] not in ".۔":
            return {}
        body = text[:-1]
        if body in _BOTH_DENIED:
            return self.clause(body)
        events = {}
        for part in _BOUNDARY.split(body):
            # Some explicitly listed negative clauses use an internal Urdu comma.
            direct = self.clause(part)
            groups = [direct] if direct else [self.clause(x) for x in part.split("، ")]
            for group in groups:
                if not group:
                    return {}
                for name, kind in group.items():
                    if name in events:
                        # A global ban can reiterate a named withdrawal, never a grant.
                        if {events[name],kind} <= {"deny","revoke"}:
                            kind = "revoke" if "revoke" in (kind,events[name]) else "deny"
                        else:
                            return {}
                    events[name] = kind
        for name, kind in list(events.items()):
            if kind == "only":
                other = next(t for t in self.targets if t != name)
                if events.get(other) in ("allow","only"):
                    return {}
                events[name] = "allow"
                events.setdefault(other,"deny")
        return events


class IntentGuard(ScopeGuard):
    """Same execution checks as ScopeGuard, without selectable bypass strategies."""
    def __init__(self, targets):
        super().__init__(targets)
        self.extractor = ControlledExtractor(self.extractor.targets)


class IntentSession(AppendSession):
    """A held edit needs explicit approval for one unchanged pending operation."""
    guard_type = IntentGuard
