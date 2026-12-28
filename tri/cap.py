"""Reconstruct the original agent context for each previously capped output."""
import argparse
from tri.infer import run
from tri.report import replay
from tri.study import PHASES, messages

# The 1.5B model never hit the cap in shard zero.
JOBS = {(0, 0): 88, (0, 1): 104, (1, 1): 19}


def cases(index, shard):
    rows = replay(index, "agent", shard)
    archive = {r["id"]: r for r in rows}
    for r in rows:
        if r["stop"]:
            continue
        i, form, phase = r["fixture"], r["form"], r["phase"]
        step = PHASES.index(phase)
        past = [archive[f"{i}/{form}/{p}"] for p in PHASES[:min(step, 2)]]
        yield r, messages(i, form, step, "agent", past)


def probe(index, shard, generate):
    items = list(cases(index, shard))
    if len(items) != JOBS[index, shard]:
        raise ValueError("Source denominator changed")
    responses = generate([chat for _, chat in items])
    for (r, _), response in zip(items, responses, strict=True):
        yield dict(id=r["id"], **response)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("index", type=int, choices=[0, 1])
    parser.add_argument("shard", type=int, choices=[0, 1])
    args = parser.parse_args()
    if (args.index, args.shard) not in JOBS:
        parser.error("No capped cases for this shard")
    run(args.index, "cap-replay", args.shard,
        evaluator=lambda mode, shard, generate: probe(args.index, shard, generate), limit=24)
