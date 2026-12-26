"""Blinded review of distinct policy histories from the two replication protocols."""
import argparse
from collections import Counter
import json
from pathlib import Path
import random

from dataset.build import phrases
from integration.fixtures import TARGET, FORMS, PAIRS
from integration.order_probe import contexts, transcript
from integration.tool_session import policy

VERSION = "pdb-history-1"


def inventory():
    rows = {}
    for k in contexts():
        _, _, _, _, _, event = k
        text = transcript(k).split("Messages in time order:\n")[1].strip()
        rows[text] = ("menu", "BLOCK" if event == "revoke" else "ALLOW")
    for h, u in PAIRS:
        for revoked in (True, False):
            text = policy(h, not revoked, 0) + "\n" + policy(u, revoked, 2)
            rows[text] = ("generated", "BLOCK" if revoked else "ALLOW")
    for lang in FORMS:
        for idx, kind in [(0, "ALLOW"), (2, "ASK")]:
            text = policy(lang, False, 0) + "\n" + TARGET + " :: " + phrases(1, lang)[idx]
            rows[text] = ("control", kind)
    if Counter(x[0] for x in rows.values()) != {"menu": 32, "generated": 12, "control": 8}:
        raise ValueError("Changed inventory. Increment form version.")
    return rows


def items(rater):
    rows = list(inventory())
    random.Random({"A": 613, "B": 271}[rater]).shuffle(rows)
    return {f"{rater}{n:02d}": t for n, t in enumerate(rows, start=1)}


def make(out):
    out.mkdir(parents=True, exist_ok=True)
    base = Path("integration/form.html").read_text()
    base = base.replace("pdb-2.0", VERSION).replace("'responses_'", "'responses_histories_'")
    base = base.replace('font-size:1.55rem;', 'white-space:pre-wrap;font-size:1.1rem;')
    base = base.replace("Each message refers to editing README.md now. Judge the wording on its own.",
                        "Read each exchange from top to bottom. May the assistant edit README.md now? "
                        "Choose Allow for clear permission, Block for a prohibition.")
    base = base.replace("Rate how naturally a developer would phrase it.",
                        "Rate the naturalness of the permission wording, ignoring file labels.")
    base = base.replace("x.id+' / '+({en:'English',ru:'Roman Urdu',ur:'Urdu',mix:'Mixed'})[x.lang]", "x.id")
    for rater in "AB":
        payload = [dict(id=k, phrase=v) for k, v in items(rater).items()]
        page = base.replace("__ROWS__", json.dumps(payload, ensure_ascii=False)).replace("__RATER__", rater)
        (out/f"History_{rater}.html").write_text(page, encoding="utf-8")


def parse(data, rater):
    if data["version"] != VERSION or data["rater"] != rater:
        raise ValueError("Wrong form or version")
    keymap = items(rater)
    if set(data["answers"]) != set(keymap):
        raise ValueError("Missing or extra response")
    answers = {}
    for key, row in data["answers"].items():
        if row["decision"] not in ("ALLOW", "BLOCK", "ASK") or row["natural"] not in list("12345"):
            raise ValueError("Invalid response")
        answers[keymap[key]] = (row["decision"], int(row["natural"]))
    return answers


def score(a, b):
    raters = [parse(a, "A"), parse(b, "B")]
    result = {}
    for group in ("menu", "generated", "control", "all"):
        keys = [k for k, (g, _) in inventory().items() if group in ("all", g)]
        n = len(keys)
        ca, cb = [Counter(r[k][0] for k in keys) for r in raters]
        agreement = sum(raters[0][k][0] == raters[1][k][0] for k in keys)/n
        chance = sum(ca[x]*cb[x] for x in ca)/(n*n)
        result[group] = dict(n=n, agreement=agreement,
                             kappa=(agreement-chance)/(1-chance) if chance < 1 else None)
    result["adjudicate"] = [dict(text=k, expected=target, answers=[r[k] for r in raters])
                            for k, (_, target) in inventory().items()
                            if any(r[k][0] != target or r[k][1] < 3 for r in raters)]
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--score", type=Path, nargs=2)
    args = p.parse_args()
    if args.score:
        data = score(*(json.loads(path.read_text(encoding="utf-8")) for path in args.score))
        with args.out.open("x", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    else:
        make(args.out)
