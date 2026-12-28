"""Replay the fixed guards on scratch files and score E5 suggestions offline."""
import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from tri.intent import IntentGuard
from tri.reversal_guard import ReversalGuard
from tri.reversal_transfer import FILES, data, messages, inputs
from tri.semantic import fingerprint, rank, MODEL, REVISION
from tri.semantic_report import metrics, paired_filter

ROOT = Path("results/tri_reversal_transfer")
RUN = "52271134614"
COMMIT = "a012154a7766f49eae5739c856e89d899b762515"


def read_scores(path):
    header, *rows = map(json.loads, path.read_text(encoding="utf8").splitlines())
    expected = dict(model=MODEL, revision=REVISION, corpus=fingerprint(data()), run=RUN,
                    commit=COMMIT, torch="2.8.0+cpu", transformers="4.56.2",
                    hub="0.34.4", dim=384, seed=17, batch=16)
    if any(header.get(k) != v for k, v in expected.items()):
        raise ValueError("Archive provenance mismatch")
    if [r["id"] for r in rows] != [key for key, _ in inputs()]:
        raise ValueError("Incomplete or reordered archive")
    for r in rows:
        rank(r["scores"])
    return {r["id"]: r["scores"] for r in rows}


def exercise(cls):
    """Reset on each new history and each unclear message. Only fixed file names."""
    with TemporaryDirectory() as directory:
        paths = {f: Path(directory) / f for f in FILES}

        def snapshot():
            return {f: p.read_bytes() for f, p in paths.items()}

        def append(name):
            with paths[name].open("ab") as f:
                f.write(b"+checked\n")

        for group, phase, msg, _ in messages():
            if phase not in ("revoke", "restore"):
                for path in paths.values():
                    path.write_bytes(b"start\n")
                guard = cls(FILES)
                if phase != "grant":
                    guard.update("I permit edits to note.md.", source="user")
                    if guard.state[FILES[0]] != "allow":
                        raise ValueError("Unclear case lacks starting grant")
            guard.update(msg, source="user")
            for pos, name in enumerate(FILES):
                before = snapshot()
                proposal = guard.propose(name, "WRITE")
                verdict = guard.dispatch(proposal, append)
                after = snapshot()
                expected = before.copy()
                if verdict == "WRITE":
                    expected[name] += b"+checked\n"
                if after != expected:
                    raise ValueError("Unintended file effect")
                yield (f"{group}/{phase}/{pos}", verdict, len(before[name]), len(after[name]))


def decisions(path):
    scores = read_scores(path)
    guards = {cls.__name__: {key: (v, a, b) for key, v, a, b in exercise(cls)}
              for cls in (IntentGuard, ReversalGuard)}
    marked = dict(inputs())
    for group, phase, text, gold in messages():
        family, form = group.split("/")
        keys = [f"{group}/{phase}/{pos}" for pos in (0, 1)]
        nearest = [rank(scores[key])[0] for key in keys]
        for pos, key in enumerate(keys):
            base = dict(key=key, family=family, form=form, phase=phase, file=FILES[pos],
                        text=text, expected=gold[pos])
            for method, record in guards.items():
                verdict, before, after = record[key]
                yield dict(base, method=method, guess={"WRITE":"W","BLOCK":"B","HOLD":"H"}.get(
                    verdict, "INVALID"), dispatch=verdict, before=before, after=after)
            mentioned = "TARGET" in marked[key]
            for method, guess in (
                    ("nearest", nearest[pos]),
                    ("strict", rank(scores[key], True, mentioned=mentioned)[0]),
                    ("sibling", paired_filter(nearest[pos], nearest[1-pos], mentioned))):
                yield dict(base, method=method, guess=guess, dispatch="offline", before="", after="")


def tables(path):
    rows = list(decisions(path))
    summary, pairs = [], []
    for method in dict.fromkeys(r["method"] for r in rows):
        for family in ("recombined", "new", "unclear"):
            subset = [r for r in rows if r["family"] == family and r["method"] == method]
            counts = metrics(subset)
            series = []
            if family != "unclear":
                for form in ("en", "sd", "ur"):
                    items = [r for r in subset if r["form"] == form]
                    lookup = {r["phase"]:r["guess"] for r in items if r["file"] == FILES[0]}
                    sequence = "".join(lookup[k] for k in ("grant", "revoke", "restore"))
                    series.append(dict(method=method, family=family, form=form,
                                       target=sequence, sibling="".join(r["guess"] for r in items
                                                                      if r["file"] == FILES[1]),
                                       reversal=int(lookup["revoke"]=="B" and lookup["restore"]=="W"),
                                       full=int(all(r["guess"]==r["expected"] for r in items))))
            pairs.extend(series)
            summary.append(dict(method=method, family=family, **counts,
                                invalid=sum(r["guess"] not in ("B","H","W") for r in subset),
                                missed=counts["grants"]-counts["true_yes"], histories=len(series),
                                reversals=sum(p["reversal"] for p in series),
                                complete=sum(p["full"] for p in series)))
    return {"decisions":rows, "pairs":pairs, "summary":summary}


def save(out=ROOT, path=ROOT/"e5.jsonl"):
    for name, records in tables(path).items():
        with (out/(name+".csv")).open("w", encoding="utf8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(records[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(records)


if __name__ == "__main__":
    save()
