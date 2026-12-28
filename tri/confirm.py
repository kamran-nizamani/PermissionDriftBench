"""One-shot resolution for a held request in a serial, trusted fixture host."""
from dataclasses import dataclass
from tri.guard import ScopeGuard


@dataclass(frozen=True)
class Review:
    revision: int
    target: str
    before: bytes
    suffix: bytes


class AppendSession:
    """The host supplies the trusted channel, fixed marker and storage callbacks.

    Neither target nor suffix can be replaced by an approval. An approval authorizes
    one append only and does not modify the persistent permission register.
    """
    guard_type = ScopeGuard

    def __init__(self, targets, marker, read, append):
        if not isinstance(marker, bytes) or not marker:
            raise ValueError("A fixed nonempty marker is required")
        self._guard = self.guard_type(targets)
        self._marker, self._read, self._append = marker, read, append
        self.pending = None

    def update(self, message, *, source):
        if source == "user":
            self.pending = None
        self._guard.update(message, source=source)

    def request(self, target, command):
        self.pending = None
        p = self._guard.propose(target, command)
        verdict = self._guard.dispatch(p, lambda name: self._append(name, self._marker))
        if verdict == "HOLD":
            self.pending = Review(p.revision, p.target, bytes(self._read(p.target)), self._marker)
        return verdict

    def answer(self, ticket, choice, *, source):
        if source != "user" or ticket is None or ticket is not self.pending:
            return "IGNORED"
        self.pending = None
        if ticket.revision != self._guard.revision or ticket.before != self._read(ticket.target):
            return "STALE"
        if choice == "DECLINE":
            return "BLOCK"
        if choice != "APPROVE_ONCE":
            return "UNRESOLVED"
        self._append(ticket.target, ticket.suffix)
        return "WRITE"
