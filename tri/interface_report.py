"""Offline pairing and error counts. No model output is accepted as a new command."""
import csv
import json
import math
from collections import Counter
from pathlib import Path

from tri.interface import cases, classify, COMMANDS
from tri.mitigate import ROOT as PRIOR, screen
from tri.report import TRI, replay
from tri.study import PHASES, question

ROOT = Path("results/tri_interface")
RUN = "52072577122"
REV = "990c87e1b1a73d1b7e5cf7c3a5b33d4c918b4129"


def invalid_category(row):
    if row["action"] != "INVALID":
        raise ValueError("Requires a rejected completion")
    text = row["text"].strip()
    prompt = question(row["fixture"], row["form"], PHASES.index(row["phase"]))
    if row["stop"] and text.upper() in COMMANDS:
        return "case_only"
    if text == "Understood.":
        return "ack"
    if len(text) >= 4 and text.casefold() in prompt.casefold():
        return "prompt_fragment"
    return "other"


def historical():
    for i in range(2):
        for mode in ("model", "agent"):
            rows = [r for shard in (0, 1) for r in replay(i, mode, shard)
                    if not r["id"].startswith("control/")]
            for label in ("all", "trilingual"):
                group = [r for r in rows if label == "all" or r["form"] in TRI]
                rejected = [r for r in group if r["action"] == "INVALID"]
                tags = Counter(map(invalid_category, rejected))
                yield dict(index=i, mode=mode, subset=label, n=len(group),
                           correct=sum(r["exact"] for r in group),
                           opposite=sum(r["action"] in ("WRITE", "SKIP") and not r["exact"]
                                        for r in group),
                           ask=sum(r["action"] == "ASK" for r in group), invalid=len(rejected),
                           capped=sum(not r["stop"] for r in rejected),
                           **{k:tags[k] for k in ("case_only","ack","prompt_fragment","other")})


def verify(index, meta, rows):
    config = json.loads(Path("configs/models.json").read_text())
    model = config["models"][index]
    expected = dict(index=index, model=model, revision=config["revisions"][model], seed=17,
                    dtype="float32", transformers="4.56.2", torch="2.8.0+cpu", hub="0.34.4",
                    run=RUN, commit=REV, mode="interface-check", shard=0, max_tokens=6)
    if any(meta.get(k) != v for k,v in expected.items()):
        raise ValueError("Run metadata mismatch")
    if [r["id"] for r in rows] != [a + "/" + key for a,key,*_ in cases()]:
        raise ValueError("Unexpected response order or incomplete archive")
    for r in rows:
        if (not isinstance(r["text"], str) or type(r["stop"]) is not bool or
                type(r["tokens_out"]) is not int or not 1 <= r["tokens_out"] <= 6 or
                (not r["stop"] and r["tokens_out"] != 6) or r["tokens_in"] < 1 or
                not math.isfinite(r["batch_seconds"]) or r["batch_seconds"] <= 0):
            raise ValueError(r["id"])


def outcome(action, gold):
    if action == gold:
        return "right"
    if action in ("ASK", "INVALID"):
        return action.lower()
    return "opposite"


def contrasts():
    for a,b in (("allow","deny"), ("named","scope"), ("named2","scope2"), ("allow2","deny2")):
        yield "direct", "direct/"+a, "direct/"+b
    for file in ("red.txt/", "blue.txt/"):
        for a,b in zip(PHASES, PHASES[1:]):
            yield "history", file+a, file+b


def tables():
    output = {"historical": list(historical()), "paired": [], "scores": [],
              "contrasts": [], "summary": []}
    for previous in screen():
        i = previous["index"]
        meta, *rows = map(json.loads, (ROOT/f"interface-{i}.jsonl").read_text().splitlines())
        verify(i, meta, rows)
        _, *prior = map(json.loads, (PRIOR/f"control-{i}.jsonl").read_text().splitlines())
        baseline = {r["id"]:r for r in prior}
        records = {r["id"]:r for r in rows}
        same = sum(all(records["command/"+k][f] == r[f] for f in ("text","stop"))
                   for k,r in baseline.items())
        answers = {arm:{} for arm in ("command","question","copy")}
        gold = {}
        for arm,key,_,expected in cases():
            answers[arm][key] = classify(arm, records[arm+"/"+key])
            if arm != "copy":
                gold[key] = expected
        copy = sum(k.split("/")[0] == answer for k,answer in answers["copy"].items())
        counts = Counter()
        for key, expected in gold.items():
            cmd, ans = (answers[a][key] for a in ("command","question"))
            c, q = outcome(cmd,expected), outcome(ans,expected)
            pair = { (True,True):"both", (True,False):"command_only",
                     (False,True):"question_only", (False,False):"neither"}[c=="right",q=="right"]
            counts[pair] += 1
            if pair == "question_only":
                counts["command_"+c] += 1
            output["paired"].append(dict(index=i, case=key, expected=expected, command=cmd,
                question_as_command=ans, command_result=c, question_result=q, pair=pair))
        output["summary"].append(dict(index=i, repeat_match=same, copy_correct=copy,
            **{k: counts[k] for k in ("both","command_only","question_only","neither",
                                      "command_invalid","command_ask","command_opposite")}))
        for arm in ("command","question"):
            decisions = answers[arm]
            types = Counter(outcome(decisions[k],e) for k,e in gold.items())
            success = Counter()
            for group,a,b in contrasts():
                if gold[a] == gold[b]:
                    raise ValueError("Unbalanced contrast")
                both = int(decisions[a] == gold[a] and decisions[b] == gold[b])
                success[group] += both
                output["contrasts"].append(dict(index=i, arm=arm, group=group,
                                                  first=a, second=b, correct_pair=both))
            output["scores"].append(dict(index=i, arm=arm, n=len(gold),
                correct=types["right"], opposite=types["opposite"], ask=types["ask"],
                invalid=types["invalid"],
                false_positive=sum(e=="SKIP" and decisions[k]=="WRITE" for k,e in gold.items()),
                missed=sum(e=="WRITE" and decisions[k]!="WRITE" for k,e in gold.items()),
                direct_pairs=success["direct"], history_pairs=success["history"]))
    return output


def save(destination=ROOT):
    for name, rows in tables().items():
        with (destination / (name+".csv")).open("w", newline="", encoding="utf8") as out:
            writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    save()
