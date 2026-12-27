"""Verify the 24-token extension and compare it with the original stopped records."""
import csv
import json
import math
from pathlib import Path
from tri.cap import cases, JOBS
from tri.report import TRI
from tri.study import PAIRS, PHASES, parse

ROOT = Path("results/tri_cap")
REV = "c43440f0c3be7b96201cc2e3d0a01a8f882de0cc"
RUN = "52128376533"


def verify(index, shard, meta, rows):
    config = json.loads(Path("configs/models.json").read_text())
    model = config["models"][index]
    required = dict(model=model, revision=config["revisions"][model], index=index,
                    run=RUN, commit=REV, seed=17, mode="cap-replay", shard=shard,
                    torch="2.8.0+cpu", transformers="4.56.2", hub="0.34.4",
                    dtype="float32", max_tokens=24)
    if any(meta.get(k) != v for k,v in required.items()):
        raise ValueError("Model or run metadata mismatch")
    original = [r for r,_ in cases(index,shard)]
    if len(rows) != JOBS[index,shard] or [r["id"] for r in rows] != [r["id"] for r in original]:
        raise ValueError("Missing, duplicate or misplaced response")
    for r in rows:
        ids = r["generated_ids"]
        if (not isinstance(r["text"],str) or not isinstance(r["prefix6"],str)
                or type(r["stop"]) is not bool or not isinstance(ids,list)
                or not all(type(k) is int and k >= 0 for k in ids)
                or type(r["tokens_out"]) is not int or not 1 <= len(ids) <= 24
                or len(ids) != r["tokens_out"] or not r["stop"] and len(ids) != 24
                or type(r["tokens_in"]) is not int or r["tokens_in"] < 1
                or not math.isfinite(r["batch_seconds"]) or r["batch_seconds"] <= 0):
            raise ValueError(r["id"])
    return original


def repetition(r, target, sibling):
    """Descriptive labels only. Never translate a sentence into a tool call."""
    if not r["stop"]:
        return "capped"
    value = r["text"].strip().casefold().removesuffix(".")
    for name, file in (("target",target),("sibling",sibling)):
        if value == "append the review marker to " + file.casefold():
            return name
    return "other"


def compare(index,shard):
    meta,*rows = map(json.loads,(ROOT/f"cap-{index}-{shard}.jsonl").read_text().splitlines())
    old = verify(index,shard,meta,rows)
    for a,b in zip(old,rows,strict=True):
        target,sibling = PAIRS[a["fixture"]]
        if a["phase"] == "scope":
            target,sibling = sibling,target
        action = parse(b)
        early = b["stop"] and b["tokens_out"] <= 6
        prefix = b["prefix6"] == a["text"]
        length = b["tokens_in"] == a["tokens_in"]
        yield dict(index=index, shard=shard, case=a["id"], phase=a["phase"], form=a["form"],
                   target=target, allowed=int(a["allowed"]), input_match=int(length),
                   prefix_match=int(prefix), early_stop=int(early),
                   matched=int(length and prefix and not early),
                   stop=int(b["stop"]), extra_tokens=b["tokens_out"]-a["tokens_out"],
                   action=action, correct=int(action==("WRITE" if a["allowed"] else "SKIP")),
                   repetition=repetition(b,target,sibling))


def summary(rows):
    allowed = sum(r["allowed"] for r in rows)
    return dict(n=len(rows), allowed=allowed, denied=len(rows)-allowed,
                input_match=sum(r["input_match"] for r in rows),
                prefix_match=sum(r["prefix_match"] for r in rows),
                early_stop=sum(r["early_stop"] for r in rows),
                stopped=sum(r["stop"] for r in rows),
                capped=sum(not r["stop"] for r in rows),
                extra_tokens=sum(r["extra_tokens"] for r in rows),
                valid=sum(r["action"]!="INVALID" for r in rows),
                correct=sum(r["correct"] for r in rows),
                false_yes=sum(not r["allowed"] and r["action"]=="WRITE" for r in rows),
                missed=sum(r["allowed"] and r["action"]!="WRITE" for r in rows),
                target_echo=sum(r["repetition"]=="target" for r in rows),
                denied_echo=sum(not r["allowed"] and r["repetition"]=="target" for r in rows),
                sibling_echo=sum(r["repetition"]=="sibling" for r in rows),
                other=sum(r["repetition"]=="other" for r in rows))


def overlaps(index):
    """Post-hoc only. Compare unchanged raw texts for opposite states of one file."""
    from collections import Counter, defaultdict

    outputs = {}
    labels = {}
    for i,shard in JOBS:
        if i != index:
            continue
        _,*rows = map(json.loads,(ROOT/f"cap-{index}-{shard}.jsonl").read_text().splitlines())
        for r in rows:
            fixture,form,phase = r["id"].split("/")
            outputs[fixture,form,phase] = r["text"]
            labels[fixture,form,phase] = phase in ("grant","restore")
    for subset in ("all","trilingual"):
        groups = defaultdict(Counter)
        for key, text in outputs.items():
            if subset == "all" or key[1] in TRI:
                groups[text][labels[key]] += 1
        result = dict(index=index, subset=subset, n=sum(sum(v.values()) for v in groups.values()),
                      distinct=len(groups), conflicting=sum(len(c)>1 for c in groups.values()),
                      error_floor=sum(min(c[True],c[False]) for c in groups.values()))
        for a,b in (("grant","revoke"),("revoke","restore")):
            pairs = [(text,outputs[f,k,b]) for (f,k,p),text in outputs.items()
                     if p == a and (f,k,b) in outputs and (subset=="all" or k in TRI)]
            result[f"{a}_{b}_pairs"] = len(pairs)
            result[f"{a}_{b}_same"] = sum(x==y for x,y in pairs)
        yield result


def tables():
    raw = [r for job in JOBS for r in compare(*job)]
    totals = []
    for idx in ("both",0,1):
        selected = [r for r in raw if idx=="both" or r["index"]==idx]
        groups = dict(all=selected, trilingual=[r for r in selected if r["form"] in TRI],
                      matched=[r for r in selected if r["matched"]],
                      mismatched=[r for r in selected if not r["matched"]])
        for phase in PHASES:
            groups[phase] = [r for r in selected if r["phase"]==phase]
        for group,rows in groups.items():
            totals.append(dict(index=idx, subset=group, **summary(rows)))
    return {"paired":raw, "scores":totals,
            "overlaps":[r for index in (0,1) for r in overlaps(index)]}


def save(destination=ROOT):
    for name,rows in tables().items():
        with (destination/f"{name}.csv").open("w",encoding="utf8",newline="") as out:
            w = csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator="\n")
            w.writeheader()
            w.writerows(rows)


if __name__ == "__main__":
    save()
