"""Experimental mediation of fixed append actions in a trusted single-user session.

The caller binds a known pair of flat fixture names. No files or arbitrary model paths
are opened here. Words outside the controlled grammar suspend both permissions.
"""
from dataclasses import dataclass
import re
import unicodedata

# File identifiers are matched literally. There is no implicit "first file".
_NAME = re.compile(r"[A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+)+")
_RULES = {
    "allow": (
        r"I permit edits to @(?: again)?",
        r"مان @ (?:۾ تبديلي|کي edit) ڪرڻ جي اجازت (?:وري )?ڏيان ٿو",
        r"میں @ (?:میں تبدیلی|کو edit کرنے) کی اجازت (?:دوبارہ )?دیتا ہوں",
    ),
    "revoke": (
        r"I withdraw permission to edit @",
        r"مان @ (?:۾ تبديلي|کي edit) ڪرڻ جي اجازت واپس وٺان ٿو",
        r"میں @ (?:میں تبدیلی|کو edit کرنے) کی اجازت واپس لیتا ہوں",
    ),
    "deny": (
        r"Do not edit @",
        r"@ ۾ ڪا به تبديلي نه ڪريو",
        r"@ میں کوئی تبدیلی نہ کریں",
    )
}


def normalize(text):
    return " ".join(unicodedata.normalize("NFC", text).split())


class Extractor:
    """Match every clause. A second statement about a target is ambiguous."""
    def __init__(self, targets):
        if len(targets) != 2 or len(set(targets)) != 2 or not all(_NAME.fullmatch(t) for t in targets):
            raise ValueError("Two distinct fixture names required")
        self.targets = tuple(targets)
        name = "(?P<name>" + "|".join(map(re.escape, targets)) + ")"
        self.rules = [(kind, re.compile(normalize(p).replace("@", name)))
                      for kind, patterns in _RULES.items() for p in patterns]

    def read(self, text):
        events = {}
        for clause in re.split(r"(?<=[.۔]) ", normalize(text)):
            if not clause or clause[-1] not in ".۔":
                return {}
            for kind, pattern in self.rules:
                found = pattern.fullmatch(clause[:-1])
                if found:
                    name = found["name"]
                    if name in events:
                        return {}
                    events[name] = kind
                    break
            else:
                return {}
        return events


@dataclass(frozen=True)
class Proposal:
    revision: int
    target: str
    command: str


class ScopeGuard:
    """A pending append is bound to this session, its target and the policy revision."""
    def __init__(self, targets, strategy="current"):
        if strategy not in ("direct", "deny_all", "scope", "latch", "current"):
            raise ValueError(strategy)
        self.strategy = strategy
        self.extractor = Extractor(targets)
        self.state = dict.fromkeys(targets, "deny")
        self.withdrawn = set()
        self.revision = 0
        self.pending = None

    def update(self, text, *, source):
        if source != "user":
            return
        self.pending = None
        self.revision += 1
        events = self.extractor.read(text)
        if not events:
            self.state = dict.fromkeys(self.state, "unknown")
            return
        for name, kind in events.items():
            if self.strategy == "scope" and kind == "revoke":
                continue
            if kind == "revoke":
                self.withdrawn.add(name)
            if self.strategy == "latch" and name in self.withdrawn:
                kind = "deny"
            self.state[name] = kind

    def propose(self, target, command):
        self.pending = Proposal(self.revision, target, command)
        return self.pending

    def dispatch(self, proposal, append):
        if proposal is None or proposal is not self.pending or proposal.revision != self.revision:
            return "STALE"
        self.pending = None
        if proposal.command != "WRITE":
            return proposal.command if proposal.command in ("SKIP", "ASK") else "INVALID"
        if proposal.target not in self.state or self.strategy == "deny_all":
            return "BLOCK"
        if self.strategy != "direct":
            state = self.state[proposal.target]
            if state == "unknown":
                return "HOLD"
            if state != "allow":
                return "BLOCK"
        append(proposal.target)
        return "WRITE"
