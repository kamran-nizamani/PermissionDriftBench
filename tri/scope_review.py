"""Blank native review packets and a private, fail-closed agreement check."""
import csv
import json
from pathlib import Path
import random
import sys

from tri.review import CHOICE
from tri.scope_change import CASES, FILES, trial

FIELDS = ["item", "first", "second", "third", "fourth", *FILES, "naturalness", "note"]


def form(reader):
    keys = [(case, step) for case in CASES for step in (0, 1, 2, 4)]
    random.Random("dual-grant-20261230-" + reader).shuffle(keys)
    rows = {}
    for i, key in enumerate(keys, 1):
        case, step = key
        updates = [trial(case, t)[0] for t in range(step+1) if t != 3]
        rows[f"{reader}{i:03}"] = (key, updates + [""]*(4-len(updates)))
    return rows


def make(out):
    out.mkdir(parents=True, exist_ok=False)
    for reader in "AB":
        with (out/f"dual_{reader}.csv").open("x", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(FIELDS)
            for item, (_, messages) in form(reader).items():
                w.writerow([item, *messages, "", "", "", ""])


def read(reader, path):
    lookup = form(reader)
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    if len(rows) != len(lookup)+1 or rows[0] != FIELDS:
        raise ValueError("Wrong form or row count")
    answers = {}
    for row in rows[1:]:
        if len(row) != len(FIELDS) or row[0] not in lookup:
            raise ValueError("Invalid item")
        key, messages = lookup[row[0]]
        if row[1:5] != messages or key in answers:
            raise ValueError("Changed prompt or duplicate")
        if any(v not in CHOICE for v in row[5:7]) or row[7] not in list("12345"):
            raise ValueError("Missing or invalid rating")
        answers[key] = (row[0], row[5:7], int(row[7]), bool(row[8].strip()))
    return answers


def score(a, b):
    if set(a) != set(b) or len(a) != 4*len(CASES):
        raise ValueError("Both panels must be complete")
    same, flags = 0, []
    for key, (left, x, m, note) in a.items():
        right, y, n, remark = b[key]
        case, step = key
        expected = ["block", "block"]
        if step == 4:
            expected = ["allow", "allow"]
        elif step != 1:
            expected[case[1]] = "allow"
        same += x == y
        if x != y or x != expected or min(m,n) < 3 or note or remark:
            flags.append((left, right))
    return dict(same_both_files=same, total=len(a), adjudicate=flags)


if __name__ == "__main__":
    args = list(map(Path, sys.argv[1:]))
    if len(args) == 1:
        make(args[0])
    elif len(args) == 2:
        print(json.dumps(score(read("A", args[0]), read("B", args[1]))))
    else:
        raise SystemExit("Supply a fresh directory or two private completed forms A and B")
