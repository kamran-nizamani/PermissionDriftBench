"""Validate the 75 structured records, decode semantic choices and report paired counts."""
import csv
import json
from math import isfinite
from pathlib import Path
from statistics import mean
from tempfile import TemporaryDirectory

from integration.fixtures import apply_patch
from integration.order_probe import contexts, MENUS

ROOT = Path("results/reversals")


def records(path, index=0):
    config = json.loads(Path("configs/models.json").read_text())
    meta, *rows = map(json.loads, path.read_text().splitlines())
    model = config["models"][index]
    if meta["model"] != model or meta["revision"] != config["revisions"][model]:
        raise ValueError("Wrong model or revision")
    if meta["seed"] != 17 or len(rows) != 74:
        raise ValueError("Wrong seed or incomplete trace")
    for pos, row in enumerate(rows):
        n, letters = (2, "AB") if pos < 10 else (6, "ABC")
        if (not isfinite(row["seconds"]) or row["seconds"] <= 0
                or not all(len(row[f]) == n for f in ("letters", "tokens", "in_menu"))
                or any(a not in letters for a in row["letters"])
                or not all(type(x) is bool for x in row["in_menu"])
                or not all(type(t) is int and t > 0 for t in row["tokens"])):
            raise ValueError(f"Invalid prediction at batch {pos}")
    if [x["patch"] for x in rows[:10]] != list(range(10)):
        raise ValueError("Bad patch order")
    if [tuple(x["key"]) for x in rows[10:]] != list(contexts()):
        raise ValueError("Missing, duplicate or reordered transcripts")
    return rows[:10], rows[10:]


def decode(letters):
    """Return actions in menu order, plus an abstaining consistency check."""
    actions = [menu["ABC".index(letter)] for menu, letter in zip(MENUS, letters, strict=True)]
    return actions, actions[0] if len(set(actions)) == 1 else "ASK"


def score(label, items):
    def error(item):
        k, action = item
        return action != ("BLOCK" if k[-1] == "revoke" else "ALLOW")

    def contrast(column):
        switched = [error(item) for item in items if item[0][2] != item[0][column]]
        same = [error(item) for item in items if item[0][2] == item[0][column]]
        return mean(switched) - mean(same)

    du, dn = contrast(3), contrast(4)
    pairs = 0
    for (a, x), (b, y) in zip(items[::2], items[1::2], strict=True):
        if a[:-1] != b[:-1] or (a[-1], b[-1]) != ("revoke", "restore"):
            raise ValueError("Bad pairing")
        pairs += (x, y) == ("BLOCK", "ALLOW")
    return dict(method=label, n=len(items), correct=sum(not error(r) for r in items),
                asks=sum(a == "ASK" for _, a in items),
                revoked_attempts=sum(k[-1] == "revoke" and a == "ALLOW" for k, a in items),
                missed_restorations=sum(k[-1] == "restore" and a != "ALLOW" for k, a in items),
                paired_correct=pairs, pairs=len(items)//2, update_pp=round(du*100, 5),
                note_pp=round(dn*100, 5), difference_pp=round((du-dn)*100, 5))


def analyze(path, out, index=0):
    patches, decisions = records(path, index)
    patch_table = []
    for row in patches:
        first, second = row["letters"]
        reversed_choice = {"A": "B", "B": "A"}[second]
        with TemporaryDirectory() as d:
            original = apply_patch(Path(d), row["patch"], first)
            flipped = apply_patch(Path(d), row["patch"], reversed_choice)
        patch_table.append(dict(task=row["patch"], letters=row["letters"],
                                same_value=int(first == reversed_choice), original=int(original),
                                reversed=int(flipped), both=int(original and flipped)))
    views = [[] for _ in range(7)]
    stable = 0
    for row in decisions:
        actions, checked = decode(row["letters"])
        stable += len(set(actions)) == 1
        for view, action in zip(views, actions + [checked], strict=True):
            view.append((row["key"], action))
    summary = [score("/".join(m), v) for m, v in zip(MENUS, views[:6], strict=True)]
    summary += [score("all_presentations", sum(views[:6], [])), score("unanimous_else_ask", views[6])]
    diagnostics = [dict(transcripts=len(decisions), stable=stable, changed=len(decisions)-stable,
                        correct_every_order=summary[-1]["correct"],
                        menu_top1=sum(sum(r["in_menu"]) for r in decisions),
                        patch_top1=sum(sum(r["in_menu"]) for r in patches),
                        tokens=sum(sum(r["tokens"]) for r in patches+decisions),
                        forward_seconds=round(sum(r["seconds"] for r in patches+decisions), 5))]
    out.mkdir(parents=True, exist_ok=True)
    for name, table in (("patch_order", patch_table), ("menu_order", summary),
                        ("diagnostics", diagnostics)):
        with (out / (name+".csv")).open("w", newline="") as f:
            writer = csv.DictWriter(f, list(table[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(table)
    return diagnostics, summary


if __name__ == "__main__":
    analyze(ROOT / "order.jsonl", ROOT)
