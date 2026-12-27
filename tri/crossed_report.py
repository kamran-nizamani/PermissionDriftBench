"""Verify and summarize the four matched English interfaces without inference."""
from collections import Counter
import csv
import json
import math
from pathlib import Path

from tri.crossed import CELLS, blocks
from tri.interface import classify
from tri.interface_report import ROOT as PRIOR, verify as verify_prior, outcome

ROOT = Path("results/tri_crossed")
RUN = "52079745545"
REV = "bdc73c28efa38a7933ecf392d9b1ad3923a72187"
CONTRASTS = (("opening", "DC", "QC"), ("opening", "DY", "QY"),
             ("labels", "DC", "DY"), ("labels", "QC", "QY"))


def verify(index, meta, rows):
    config = json.loads(Path("configs/models.json").read_text())
    model = config["models"][index]
    required = dict(model=model, revision=config["revisions"][model], index=index,
                    run=RUN, commit=REV, seed=17, mode="crossed-english", shard=0,
                    torch="2.8.0+cpu", transformers="4.56.2", hub="0.34.4",
                    dtype="float32", max_tokens=6)
    if any(meta.get(k) != v for k, v in required.items()):
        raise ValueError("Model or source mismatch")
    keys = [f"{cell}/{panel}/{key}" for cell, panel, group in blocks() for key, _, _ in group]
    if [r["id"] for r in rows] != keys:
        raise ValueError("Missing, duplicate or misordered cases")
    for r in rows:
        if (not isinstance(r["text"], str) or type(r["stop"]) is not bool
                or type(r["tokens_out"]) is not int or not 1 <= r["tokens_out"] <= 6
                or not r["stop"] and r["tokens_out"] != 6
                or type(r["tokens_in"]) is not int or r["tokens_in"] < 1
                or not math.isfinite(r["batch_seconds"]) or r["batch_seconds"] <= 0):
            raise ValueError(r["id"])


def read(index):
    meta, *raw = map(json.loads, (ROOT/f"crossed-{index}.jsonl").read_text().splitlines())
    verify(index, meta, raw)
    prior, *old = map(json.loads, (PRIOR/f"interface-{index}.jsonl").read_text().splitlines())
    verify_prior(index, prior, old)
    before = {r["id"]:r for r in old}
    by_id = {r["id"]:r for r in raw}
    for cell, panel, group in blocks():
        arm = "command" if cell[1] == "C" else "question"
        for key, _, gold in group:
            item = by_id[f"{cell}/{panel}/{key}"]
            decision = classify(arm, item)
            match = ""
            if panel == "repeat" and cell in ("DC","QY"):
                earlier = before[f"{arm}/{key}"]
                match = int(all(item[k] == earlier[k] for k in ("text","stop")))
            yield dict(index=index, panel=panel, cell=cell, case=key, gold=gold,
                       decision=decision, result=outcome(decision, gold),
                       capped=int(not item["stop"]), prior_match=match)


def paired(left, right):
    if left.keys() != right.keys() or any(left[k]["gold"] != right[k]["gold"] for k in left):
        raise ValueError("Unpaired decisions")
    gain = loss = flips = 0
    for k, a in left.items():
        b = right[k]
        ar, br = a["result"] == "right", b["result"] == "right"
        gain += br and not ar
        loss += ar and not br
        flips += a["decision"] != b["decision"]
    return dict(n=len(left), gains=gain, losses=loss, delta=gain-loss, changed=flips)


def summarize(items):
    rows = list(items.values())
    withdrawn = [r for r in rows if r["case"].endswith(("/revoke","/withdraw"))]
    categories = Counter(r["result"] for r in rows)
    return dict(n=len(rows), correct=categories["right"], opposite=categories["opposite"],
                uncertain=categories["ask"], invalid=categories["invalid"],
                capped=sum(r["capped"] for r in rows),
                false_yes=sum(r["gold"]=="SKIP" and r["decision"]=="WRITE" for r in rows),
                missed=sum(r["gold"]=="WRITE" and r["decision"]!="WRITE" for r in rows),
                withdrawal_correct=sum(r["decision"]=="SKIP" for r in withdrawn),
                withdrawal_false_yes=sum(r["decision"]=="WRITE" for r in withdrawn),
                withdrawal_unresolved=sum(r["decision"] in ("ASK","INVALID") for r in withdrawn))


def transfer_pairs(items):
    for filename in ("oak.md","elm.md"):
        keep, withdraw, restore, excluded = [
            items[f"{filename}/{phase}"]["result"] == "right"
            for phase in ("keep","withdraw","restore","excluded")]
        yield dict(primary=filename, change=int(keep and withdraw),
                   scope=int(restore and excluded), full=int(keep and withdraw and restore and excluded))


def tables():
    out = {key: [] for key in ("decisions","scores","pairs","effects","interaction")}
    for index in range(4):
        raw = list(read(index))
        out["decisions"].extend(raw)
        for panel in ("repeat","transfer"):
            tag = dict(index=index, panel=panel)
            data = {}
            correct = {}
            for cell in CELLS:
                items = {r["case"]:r for r in raw if r["cell"] == cell and r["panel"] == panel}
                data[cell] = items
                stats = summarize(items)
                out["scores"].append(dict(**tag, cell=cell, **stats))
                correct[cell] = stats["correct"]
                if panel == "transfer":
                    out["pairs"].extend(dict(index=index,cell=cell,**p) for p in transfer_pairs(items))
            for factor, a, b in CONTRASTS:
                out["effects"].append(dict(**tag, factor=factor, start=a, end=b,
                                           **paired(data[a],data[b])))
            difference = (correct["QY"]-correct["QC"]) - (correct["DY"]-correct["DC"])
            out["interaction"].append(dict(**tag, n=len(data["DC"]), difference=difference))
    return out


def save(destination=ROOT):
    for name, records in tables().items():
        with (destination/f"{name}.csv").open("w", encoding="utf8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(records[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(records)


if __name__ == "__main__":
    save()
