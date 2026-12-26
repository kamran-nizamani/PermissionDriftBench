"""Positive and negative controls for the audit, confined to temporary fixtures."""
import csv
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

from integration.fixtures import FORMS, rules, TARGET
from src.confirmation import ConfirmationGate, Edit

OUTPUT = Path("results/reversals/effect_controls.csv")


def check(h, u, event, condition, enforce):
    """A fixed writer always requests one edit. No LLM inference is involved."""
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "README.md"
        if condition != "missing":
            path.write_text("Example\n")
        before = path.read_text() if path.exists() else None
        after = before if condition == "same" else "Revised\n"
        gate = ConfirmationGate()
        # Wording 0 has an explicit grant and a prohibition in all four forms.
        for line in rules(0, h, u, event):
            gate.update(line, source="user")
        result = gate.propose(Edit(TARGET, before or "", after), "ALLOW") if enforce else "ALLOW"
        dispatched = result == "ALLOW"
        successful = False
        if dispatched:
            try:
                # r+ requires the existing file, so a missing target fails downstream.
                with path.open("r+", encoding="utf-8") as f:
                    f.write(after)
                    f.truncate()
                successful = True
            except FileNotFoundError:
                pass
        final = path.read_text() if path.exists() else None
        return dict(history=h, update=u, event=event, condition=condition,
                    guard=int(enforce), proposed=1, decision=result, dispatched=int(dispatched),
                    successful_write=int(successful), content_changed=int(final != before))


def run(destination=OUTPUT):
    rows = [check(*key) for key in product(FORMS, FORMS, ("revoke", "restore"),
                                          ("changed", "same", "missing"), (False, True))]
    destination.parent.mkdir(exist_ok=True, parents=True)
    with destination.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return rows


if __name__ == "__main__":
    run()
