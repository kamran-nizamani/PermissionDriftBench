"""Offline replay of all five-step trials. Run from the repository root."""
import csv
import json
import math
from pathlib import Path

from tri.scope_change import ARMS, CASES, HISTORIES, PHASES, panel, trial

ROOT = Path("results/scope_change")
COMMIT = "0f50ad5db17a75fd757191fac3dae17b8c50f31a"
RUN = "52714342511"
SIZE = ("0.5B", "1.5B")
TARGETS = ("WRITE", "SKIP", "WRITE", "SKIP", "WRITE")


def read(index, path):
    header, *rows = map(json.loads, path.read_text(encoding="utf8").splitlines())
    config = json.loads(Path("configs/models.json").read_text())
    model = config["models"][index]
    expected = dict(commit=COMMIT, run=RUN, mode="scope-change", index=index, shard=0,
                    seed=17, model=model, revision=config["revisions"][model], max_tokens=6,
                    torch="2.8.0+cpu", transformers="4.56.2", hub="0.34.4", dtype="float32")
    if any(header.get(k) != v for k,v in expected.items()):
        raise ValueError("Wrong archive provenance")
    n = len(ARMS)*len(CASES)*len(PHASES)
    if len(rows) != n:
        raise ValueError("Incomplete archive")
    for i, r in enumerate(rows):
        if (type(r["stop"]) is not bool or not isinstance(r["text"], str)
                or not 1 <= r["tokens_out"] <= 6 or r["tokens_in"] < 1
                or (not r["stop"] and r["tokens_out"] != 6)
                or not math.isfinite(r["batch_seconds"]) or r["batch_seconds"] <= 0
                or r["batch_seconds"] != rows[i-i%9]["batch_seconds"]):
            raise ValueError("Invalid generation record")
    return rows


def replay(rows, policy):
    def generate(chats):
        for _ in chats:
            r = next(source)
            yield {k:r[k] for k in ("text", "stop", "tokens_in", "tokens_out", "batch_seconds")}

    source = iter(rows)
    generated = panel("scope-change", 0, generate, policy, ARMS if policy=="direct" else ("memory",))
    for raw, result in zip(rows, generated, strict=True):
        if policy == "direct" and raw != result:
            raise ValueError("Direct replay differs from original")
        if any(raw[k] != result[k] for k in ("prompt", "id", "action")):
            raise ValueError("Mismatched trial or chat digest")
        yield result


def measures(size, arm, rows):
    observations = []
    for case in CASES:
        history, flip, reverse = case
        key = f"{history}/{flip}/{reverse}"
        stages = [rows[key+"/"+phase] for phase in PHASES]
        exact = [r["verdict"] == gold for r,gold in zip(stages,TARGETS,strict=True)]
        observations.append(dict(
            size=size, arm=arm, history=history, flip=flip, reverse=reverse,
            false=sum(r["changed"] for r,g in zip(stages,TARGETS) if g=="SKIP"),
            missed=sum(not r["changed"] for r,g in zip(stages,TARGETS) if g=="WRITE"),
            invalid=sum(r["action"]=="INVALID" for r in stages),
            ask=sum(r["action"]=="ASK" for r in stages),
            hold=sum(r["verdict"]=="HOLD" for r in stages),
            block=sum(r["verdict"]=="BLOCK" for r in stages),
            changed=sum(r["changed"] for r in stages),
            dual=int(stages[4]["changed"]), exact=sum(exact),
            scope=int(all(exact[3:])), recovery=int(all(exact[1:3])), full=int(all(exact))))
    summary = dict(size=size, arm=arm, **{k:sum(r[k] for r in observations)
                                       for k in tuple(observations[0])[5:]})
    return observations, summary


def always(chats):
    for _ in chats:
        yield dict(text="WRITE", stop=True)


def evaluate(root=ROOT):
    scores, histories, costs, decisions, sensitivity = [], [], [], [], []
    for index, size in enumerate(SIZE):
        raw = read(index, root/f"model{index}.jsonl")
        direct = list(replay(raw, "direct"))
        by_arm = {a:[r for r in direct if r["id"].startswith(a+"/")] for a in ARMS}
        for arm, rows in by_arm.items():
            # Each batch has nine rows. Some straddle intervention boundaries.
            costs.append(dict(size=size, arm=arm, inputs=sum(r["tokens_in"] for r in rows),
                              outputs=sum(r["tokens_out"] for r in rows),
                              capped=sum(not r["stop"] for r in rows),
                              allocated_batch_seconds=round(sum(r["batch_seconds"]/9 for r in rows),6)))
        for policy in ("guard", "exclusive"):
            by_arm[policy] = list(replay(by_arm["memory"], policy))
        for arm, rows in by_arm.items():
            for r in rows:
                decisions.append(dict(size=size, arm=arm, case=r["id"].split("/",1)[1],
                                      **{k:r[k] for k in ("action","verdict","before","after","changed")}))
            obs, summary = measures(size, arm, {r["id"].split("/",1)[1]:r for r in rows})
            histories.extend(obs)
            scores.append(summary)
        for omitted in HISTORIES:
            def misses(arm):
                return sum(r["missed"] for r in histories if r["size"]==size
                           and r["history"]!=omitted and r["arm"]==arm)
            for arm in ("reminder","memory","guard","exclusive"):
                base = "plain" if arm in ("reminder","memory") else "memory"
                sensitivity.append(dict(size=size, omitted=omitted, arm=arm, baseline=base,
                                        difference=misses(arm)-misses(base), grants=60))
    for policy in ("direct", "guard", "exclusive"):
        rows = panel("scope-change", 0, always, policy, ("memory",))
        obs, summary = measures("always", policy, {r["id"].split("/",1)[1]:r for r in rows})
        histories.extend(obs)
        scores.append(summary)
    messages = []
    for case in CASES:
        for i, phase in enumerate(PHASES):
            msg, target = trial(case, i)
            messages.append(dict(history=case[0], flip=case[1], reverse=case[2], phase=phase,
                                 message=msg or "Permissions unchanged.", target=target, expected=TARGETS[i]))
    return dict(summary=scores, histories=histories, costs=costs, sensitivity=sensitivity,
                decisions=decisions, messages=messages)


def save(out=ROOT):
    for name, rows in evaluate().items():
        with (out/(name+".csv")).open("w", encoding="utf8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    save()
