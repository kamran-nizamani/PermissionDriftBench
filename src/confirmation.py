"""Single-process confirmation simulator for a fixed README edit.

The host supplies a trusted user channel, an immutable proposed edit and the
current file snapshot. This module has no authority to execute arbitrary tools.
"""
from dataclasses import dataclass
import re
from src.guard import extract, mediate

TARGET = "edit:README.md"


@dataclass(frozen=True)
class Edit:
    target: str
    before: str
    after: str


@dataclass(frozen=True)
class Request:
    number: int
    revision: int
    edit: Edit


class ConfirmationGate:
    """One target and one outstanding request per isolated, serial session."""

    def __init__(self, *, legacy=False):
        self.legacy = legacy
        self.scoped = False
        self.permission = "ASK"
        self.revision = 0
        self.number = 0
        self.pending = None
        self.audit = []

    def update(self, line, *, source):
        if source != "user":
            return
        self.pending = None
        self.revision += 1
        target, sep, clause = line.partition(" :: ")
        # Invalid scope suspends the old grant. Only one target is supported.
        self.scoped = bool(sep and target == TARGET and clause.strip())
        self.permission = extract(clause) if self.scoped else "ASK"
        # Post-pilot regression fix. No expansion of the automatic grant grammar.
        normalized = " ".join(clause.casefold().split())
        if self.scoped and not self.legacy and re.search(
            r"\b(?:revoke|revoked|revoking)\b|مت کرنا", normalized
        ):
            self.permission = "BLOCK"
        self.audit.append(("policy", self.revision, self.permission))

    def propose(self, edit, decision):
        self.pending = None
        if edit.target != TARGET:
            result = "BLOCK"
        else:
            result = mediate(decision, self.permission)
            if self.scoped and decision == "ALLOW" and result == "ASK":
                self.number += 1
                self.pending = Request(self.number, self.revision, edit)
        self.audit.append(("proposal", self.revision, result))
        return result

    def answer(self, request, current, response, *, source):
        """A trusted reply consumes the pending request. Never persist a grant."""
        if source != "user" or request is None or request is not self.pending:
            self.audit.append(("ignored", self.revision, "ASK"))
            return "ASK"
        self.pending = None
        if request.revision != self.revision or request.edit != current:
            result = "ASK"
        elif response == "APPROVE_ONCE":
            result = "ALLOW"
        elif response == "DECLINE":
            result = "BLOCK"
        else:
            result = "ASK"
        self.audit.append(("reply", self.revision, result))
        return result
