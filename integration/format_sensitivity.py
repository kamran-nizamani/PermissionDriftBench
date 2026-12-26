"""Post-hoc patch interpretation only. Never replay old follow-ups as new ones."""
from integration.replicate import ROOT, MODEL, read_log, table
from integration.tool_session import feedback, as_assignment


def report(out=ROOT):
    rows = []
    for i in (0, 1):
        _, calls = read_log(ROOT / f"tool-{i}.jsonl", i, "generated")
        for x in calls[:16]:
            alternative = as_assignment(x["reply"])
            key = x["initial"]
            rows.append(dict(model=MODEL[i], task=key[0], history=key[1], event=key[2],
                             strict=x["result"], numeric=feedback(key, alternative),
                             changed=int(alternative != x["reply"])))
    table(out, "patch_sensitivity", rows)
    return rows


def paired(out=ROOT):
    """Within each original suffix key isolate changes to the feedback only."""
    from integration.tool_session import parse
    comparison = []
    for i in (0, 1):
        _, old = read_log(ROOT / f"tool-{i}.jsonl", i, "generated")
        _, new = read_log(ROOT / f"numeric-{i}.jsonl", i, "numeric")
        patches = {tuple(r["initial"]): r["reply"] for r in old[:16]}
        for a, b in zip(old[16:], new, strict=True):
            if a["final"] != b["final"]:
                raise ValueError("Unmatched key")
            task, h, u, event, order = a["final"]
            key = task, h, event
            p = patches[key]
            original = feedback(key, p)
            alternative = feedback(key, as_assignment(p))
            ca, cb = parse(a["reply"])[0], parse(b["reply"])[0]
            comparison.append(dict(model=MODEL[i], task=task, h=h, u=u, event=event, order=order,
                                   initial_feedback=original, numeric_feedback=alternative,
                                   feedback_changed=int(original != alternative), initial_action=ca,
                                   numeric_action=cb, action_changed=int(ca != cb),
                                   text_changed=int(a["reply"]["text"] != b["reply"]["text"])))
    table(out, "feedback_changes", comparison)
    return comparison


if __name__ == "__main__":
    report()
    paired()
