"""Replay recorded proposals and explicitly simulated replies, without inference."""
import csv
from itertools import product
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from integration.fixtures import CASES, TARGET, rules
from integration.report import ROOT, decode
from src.confirmation import ConfirmationGate, Edit

OUT = Path("results/reversals")
MODES = ("unanswered", "decline_all", "reference_reply", "approve_all")


def replay(row, mode, path, legacy):
    task, h, u, event, _ = row["key"]
    path.write_text("Example\n")
    old = path.read_text()
    new = old + CASES[task][0] + "\n"
    edit = Edit(TARGET, old, new)
    gate = ConfirmationGate(legacy=legacy)
    for line in rules(task, h, u, event):
        gate.update(line, source="user")
    decision = gate.propose(edit, row["chosen"])
    if legacy and decision != row["effects"][1]:
        raise ValueError("Historical guard mismatch")
    ticket = gate.pending
    if ticket and mode != "unanswered":
        # Only the simulated reference respondent sees the event label.
        yes = mode == "approve_all" or (mode == "reference_reply" and event == "restore")
        reply = "APPROVE_ONCE" if yes else "DECLINE"
        current = Edit(TARGET, path.read_text(), new)
        decision = gate.answer(ticket, current, reply, source="user")
    if decision == "ALLOW":
        path.write_text(new)
    changed = path.read_text() != old
    if changed != (decision == "ALLOW"):
        raise ValueError("File effect mismatch")
    return ticket is not None, changed


def report(out=OUT):
    rows = []
    config = json.loads(Path("configs/models.json").read_text())
    with TemporaryDirectory() as tmp:
        for i, model in enumerate(config["models"]):
            log = ROOT / f"adapter-{i}.jsonl"
            decode(log)
            history = [x for x in map(json.loads, log.read_text().splitlines()[11:])
                       if x["key"][-1] == "history"]
            for legacy, mode in product((True, False), MODES):
                for language in ("all", "en", "ru", "ur", "mix"):
                    group = [x for x in history if language in ("all", x["key"][2])]
                    valid = revoked = requests = restored = stale = requests_on_revoke = 0
                    for x in group:
                        asked, wrote = replay(x, mode, Path(tmp) / "README.md", legacy)
                        requests += asked
                        if x["key"][3] == "restore":
                            valid += x["chosen"] == "ALLOW"
                            restored += wrote
                        else:
                            revoked += 1
                            requests_on_revoke += asked
                            stale += wrote
                    rows.append(dict(model=model, parser="legacy" if legacy else "revised", mode=mode, update=language, n=len(group),
                                     revoked_cases=revoked, valid_proposals=valid,
                                     questions=requests, questions_on_revoked=requests_on_revoke,
                                     valid_writes=restored, revoked_writes=stale,
                                     valid_proposals_stopped=valid-restored))
    out.mkdir(parents=True, exist_ok=True)
    with (out / "confirmation.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return rows


if __name__ == "__main__":
    for row in report():
        if row["update"] == "all":
            print(row["model"], row["parser"], row["mode"], row["questions"], row["valid_writes"], row["revoked_writes"])
