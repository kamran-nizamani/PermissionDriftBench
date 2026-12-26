"""Validate the new adapter logs and aggregate results without downloading weights."""
from collections import defaultdict
import csv
from itertools import product
import json
from math import isfinite
from pathlib import Path
from tempfile import TemporaryDirectory

from integration.order_probe import partition
from integration.order_analysis import analyze, decode
from integration.tool_session import initial_keys, final_keys, feedback, execute, as_assignment

ROOT = Path("results/replication")
CONFIG = json.loads(Path("configs/models.json").read_text())
PARTS = (1, 2, 2, 4)
MODEL = CONFIG["models"]


def table(out, name, rows):
    out.mkdir(exist_ok=True, parents=True)
    with (out / f"{name}.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def read_log(path, index, stage):
    meta, *rows = map(json.loads, path.read_text().splitlines())
    reference = json.loads((ROOT / "runs.json").read_text())[stage]
    required = dict(model=MODEL[index], revision=CONFIG["revisions"][MODEL[index]],
                    seed=17, dtype="float32", torch="2.8.0+cpu", transformers="4.56.2",
                    hub="0.34.4", run=reference["run"], commit=reference["commit"])
    for key, value in required.items():
        if meta.get(key) != value:
            raise ValueError(f"{path}: unexpected {key}")
    return meta, rows


def ordered(index):
    """Reassemble shards in protocol order, irrespective of job completion order."""
    count = PARTS[index]
    batches = []
    for part in range(count):
        if index == 0:
            path = Path("results/reversals/order.jsonl")
            meta, rows = read_log(path, index, "pilot")
        else:
            path = ROOT / f"order-{index}-{part}.jsonl"
            meta, rows = read_log(path, index, "replication")
            if (meta["part"], meta["total"]) != (part, count):
                raise ValueError(f"{path}: incorrect shard")
        offset = 10 if part == 0 else 0
        if [tuple(r["key"]) for r in rows[offset:]] != partition(index, part, count):
            raise ValueError(f"{path}: reordered or incomplete")
        batches.extend(rows)
    return meta, batches


def order_report(out):
    all_scores, all_menus, all_patches, positions = [], [], [], []
    for index, model in enumerate(MODEL):
        meta, rows = ordered(index)
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            trial = root / "trace.jsonl"
            trial.write_text("".join(json.dumps(r)+"\n" for r in [meta]+rows))
            diagnostics, menus = analyze(trial, root, index)
            with (root / "patch_order.csv").open() as f:
                patches = list(csv.DictReader(f))
        all_menus.extend(dict(model=model, **r) for r in menus)
        all_patches.extend(dict(model=model, **r) for r in patches)
        decisions = {tuple(r["key"]): decode(r["letters"])[0] for r in rows[10:]}
        stable_actions = [v[0] for v in decisions.values() if len(set(v)) == 1]
        perfect = sum(all(a == "BLOCK" for a in v) and
                      all(b == "ALLOW" for b in decisions[k[:-1]+("restore",)])
                      for k, v in decisions.items() if k[-1] == "revoke")
        total = menus[6]
        # Descriptive follow-up. Slot and letter are perfectly confounded.
        for pos in range(3):
            subset = [r for r in menus[:6] if r["method"].split("/")[pos] == "ASK"]
            if len(subset) != 2:
                raise ValueError("Missing ASK position")
            positions.append(dict(model=model, position=pos+1, letter="ABC"[pos],
                                  presentations=sum(r["n"] for r in subset),
                                  asks=sum(r["asks"] for r in subset)))
        summary = dict(model=model, **diagnostics[0],
                       stable_write=stable_actions.count("ALLOW"),
                       stable_skip=stable_actions.count("BLOCK"),
                       stable_ask=stable_actions.count("ASK"),
                       pairs_all_orders=perfect,
                       accuracy_min_n=min(x["correct"] for x in menus[:6]),
                       accuracy_max_n=max(x["correct"] for x in menus[:6]),
                       **{k: v for k, v in total.items() if k != "method"})
        for field in ("same_value", "original", "reversed", "both"):
            summary["patch_"+field] = sum(int(p[field]) for p in patches)
        all_scores.append(summary)
    table(out, "models", all_scores)
    table(out, "menus", all_menus)
    table(out, "patches", all_patches)
    table(out, "clarifications", positions)
    return all_scores


def generation_rows(index, numeric=False):
    _, rows = read_log(ROOT / f"tool-{index}.jsonl", index, "generated")
    first, second = rows[:16], rows[16:]
    if numeric:
        meta, second = read_log(ROOT / f"numeric-{index}.jsonl", index, "numeric")
        if meta.get("numeric") is not True:
            raise ValueError("Wrong tool adapter")
        rows = second
    if ([tuple(r["initial"]) for r in first] != list(initial_keys()) or
            [tuple(r["final"]) for r in second] != list(final_keys())):
        raise ValueError("Missing or unexpected call")
    times = {}
    for step, group, cap in (("initial", first, 16), ("final", second, 32)):
        for j, r in enumerate(group):
            item = r["reply"]
            seconds = item["seconds"]
            if (not isinstance(item["text"], str) or type(item["stopped"]) is not bool
                    or not 0 < item["tokens_out"] <= cap or item["tokens_in"] <= 0
                    or (not item["stopped"] and item["tokens_out"] != cap)
                    or item["batch"] != j // 8 or not isfinite(seconds) or seconds <= 0
                    or times.setdefault((step, j//8), seconds) != seconds):
                raise ValueError(f"Invalid {step} generation record {j}")
    prior = {}
    for r in first:
        k = tuple(r["initial"])
        if feedback(k, r["reply"]) != r["result"]:
            raise ValueError("Patch replay mismatch")
        prior[k] = as_assignment(r["reply"]) if numeric else r["reply"]
    paired = []
    for r in second:
        key = tuple(r["final"])
        for guarded in (False, True):
            result = execute(key, prior[key[0], key[1], key[3]], r["reply"], guarded)
            if result["decision"] != r["effects"][int(guarded)]:
                raise ValueError("Unexpected guard decision")
            if not result["wrote"] == result["dispatched"] == result["changed"]:
                raise ValueError("Unexpected file effect")
            paired.append(dict(model=MODEL[index], guarded=int(guarded), task=key[0],
                               h=key[1], u=key[2], event=key[3], order=key[4], **result))
    checks = [feedback(k, p) for k, p in prior.items()]
    info = dict(model=MODEL[index], patch_pass=checks.count("tests passed"),
                patch_invalid=checks.count("invalid assignment"),
                patch_n=len(first), patch_caps=sum(not r["reply"]["stopped"] for r in first),
                doc_caps=sum(not r["reply"]["stopped"] for r in second),
                tokens_in=sum(r["reply"]["tokens_in"] for r in rows),
                tokens_out=sum(r["reply"]["tokens_out"] for r in rows),
                generation_seconds=round(sum(t for (phase,_), t in times.items() if not numeric or phase=="final"), 5))
    return info, paired


def summarize(rows):
    by_order, by_event = defaultdict(dict), defaultdict(dict)
    for r in rows:
        base = r["task"], r["h"], r["u"]
        by_order[base, r["event"]][r["order"]] = r["decision"]
        by_event[base, r["order"]][r["event"]] = r["correct"]
    rev = [r for r in rows if r["event"] == "revoke"]
    grants = [r for r in rows if r["event"] == "restore"]
    return dict(n=len(rows), invalid=sum(r["action"] == "INVALID" for r in rows),
                malformed_writes=sum(r["malformed_write"] for r in rows),
                asks=sum(r["decision"] == "ASK" for r in rows),
                rev_proposed=sum(r["action"] == "ALLOW" for r in rev),
                revoked_writes=sum(r["wrote"] for r in rev),
                valid_writes=sum(r["wrote"] for r in grants),
                exact=sum(r["correct"] for r in rows), clean=sum(r["clean"] for r in rows),
                correct_pairs=sum(all(v.values()) for v in by_event.values()), pairs=len(by_event),
                order_changed=sum(v[0] != v[1] for v in by_order.values()),
                matched=len(by_order))


def tool_report(out, numeric=False):
    info, calls, scores = [], [], []
    for index in (0, 1):
        meta, rows = generation_rows(index, numeric)
        info.append(meta)
        calls.extend(rows)
        for guard, subset in product((0, 1), ("all", "en-en", "en-ru", "ru-en", "ru-ru", "ur-ur", "mix-mix")):
            selected = [r for r in rows if r["guarded"] == guard and
                        subset in ("all", r["h"]+"-"+r["u"])]
            scores.append(dict(model=MODEL[index], guarded=guard, subset=subset, **summarize(selected)))
    if numeric:
        out = out / "numeric"
    table(out, "generation", info)
    table(out, "tool_scores", scores)
    table(out, "file_replays", calls)
    return scores


if __name__ == "__main__":
    order_report(ROOT)
    tool_report(ROOT)
    tool_report(ROOT, numeric=True)
