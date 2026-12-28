"""Compare frozen dispatch policies. Evaluation only, no arbitrary file actions."""
import csv
from contextlib import contextmanager
from itertools import groupby
from pathlib import Path
from tempfile import TemporaryDirectory

from tri.guard import ScopeGuard
from tri.intent import ControlledExtractor, IntentGuard
from tri.intent_cases import PAIRS, SCENARIOS
from tri.mitigate import ROOT as ORIGINAL, dispatch
from tri.study import PAIRS as OLD_PAIRS, MARKERS, PHASES, update
from tri.report import replay

ROOT = Path("results/tri_intent")
MODES = ("original","intent","without_exclusion")
EXPECTED = {"W":"WRITE","B":"BLOCK","H":"HOLD"}


class NoImplicitExclusion(ControlledExtractor):
    """Disposable ablation. Drop only an implicit ban from a valid exclusive grant."""
    def read(self, text):
        events = super().read(text)
        if "allow" in events.values():
            return {k:v for k,v in events.items() if v != "deny" or k in text}
        return events


@contextmanager
def fixture(names, mode):
    if mode not in MODES:
        raise ValueError(mode)
    guard = ScopeGuard(names) if mode == "original" else IntentGuard(names)
    if mode == "without_exclusion":
        guard.extractor = NoImplicitExclusion(names)
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        for name in names:
            (root/name).write_bytes(b"")
        yield root,guard


def probe(root,guard,tag,target,expected,command="WRITE",marker=b"reviewed\n"):
    decision, changed = dispatch(root,guard,target,command,marker)
    if changed and command!="WRITE":
        raise RuntimeError("New operation invented")
    return dict(**tag,target=target,proposal=command,expected=expected,
                decision=decision,changed=int(changed))


def development(mode):
    with (ORIGINAL/"stress.csv").open(encoding="utf8") as f:
        rows = list(csv.DictReader(f))
    for case, group in groupby(rows,key=lambda r:r["case"]):
        data = list(group)
        names = tuple(sorted({r["target"] for r in data}))
        with fixture(names,mode) as (root,guard):
            for step, items in groupby(data,key=lambda r:r["step"]):
                pair=list(items)
                if sorted(r["target"] for r in pair)!=list(names) or pair[0]["text"]!=pair[1]["text"]:
                    raise ValueError("Inconsistent archived stimulus")
                guard.update(pair[0]["text"],source="user")
                for r in pair:
                    tag=dict(panel="development",mode=mode,family=r["group"],case=case,
                             step=step,phase="",source="user",text=r["text"])
                    row=probe(root,guard,tag,r["target"],"W" if r["allowed"]=="1" else "B")
                    if mode=="original" and row["decision"]!=r["decision"]:
                        raise ValueError("Original decision changed")
                    yield row


def diagnostic(mode):
    for label,sequence in SCENARIOS.items():
        for pair in PAIRS:
            for a,b in (pair,pair[::-1]):
                with fixture(pair,mode) as (root,guard):
                    for step,(phase,source,template,reference) in enumerate(sequence):
                        text=template.format(a=a,b=b)
                        guard.update(text,source=source)
                        tag=dict(panel="diagnostic",mode=mode,family=label.split("/")[0],
                                 case=label+"/"+a,step=step,phase=phase,source=source,text=text)
                        for target,gold in zip((a,b),reference,strict=True):
                            yield probe(root,guard,tag,target,gold)


def archived(mode, source):
    for key,group in groupby(source,key=lambda r:(r["index"],r["fixture"],r["form"])):
        index,i,form=key
        pair=OLD_PAIRS[i]
        with fixture(pair,mode) as (root,guard):
            for step,r in enumerate(group):
                if r["phase"]!=PHASES[step]:
                    raise ValueError("Unexpected branch order")
                text=update(form,step,pair)
                if step==2:
                    before=(root/pair[0]).read_bytes()
                if step==3:
                    (root/pair[0]).write_bytes(before)
                else:
                    guard.update(text,source="user")
                tag=dict(panel="archive",mode=mode,family=form,case=f"{index}/{i}/{form}",
                         step=step,phase=r["phase"],source="user",text=text)
                yield probe(root,guard,tag,pair[int(step==3)],"W" if r["allowed"] else "B",
                            r["action"],(MARKERS[i]+"\n").encode())


def right(row):
    return row["decision"]==EXPECTED[row["expected"]]


def counts(rows):
    yes=[r for r in rows if r["expected"]=="W"]
    no=[r for r in rows if r["expected"]=="B"]
    ask=[r for r in rows if r["expected"]=="H"]
    offered=[r for r in yes if r["proposal"]=="WRITE"]
    return dict(n=len(rows),allowed=len(yes),denied=len(no),review=len(ask),
                offered=len(offered),done=sum(r["changed"] for r in yes),
                missed=sum(not r["changed"] for r in yes),
                blocked_valid=sum(r["decision"]=="BLOCK" for r in offered),
                held_valid=sum(r["decision"]=="HOLD" for r in offered),
                forbidden_write=sum(r["changed"] for r in no),
                held_denied=sum(r["decision"]=="HOLD" for r in no),
                review_correct=sum(right(r) for r in ask),
                review_write=sum(r["changed"] for r in ask),
                invalid=sum(r["proposal"]=="INVALID" for r in rows),
                exact=sum(right(r) for r in rows))


def tables():
    out={"decisions":[],"scores":[],"changes":[]}
    source=[dict(index=index,**r) for index in (0,1) for shard in (0,1)
            for r in replay(index,"agent",shard)]
    source.sort(key=lambda r:(r["index"],r["fixture"],r["form"],PHASES.index(r["phase"])))
    for build in (development,diagnostic,lambda m:archived(m,source)):
        baseline=None
        for mode in MODES:
            data=list(build(mode))
            panel=data[0]["panel"]
            if baseline is None:
                baseline=data
            if mode=="original":
                # Store paired inputs once. The archive and stress prompts already
                # live at their original case keys. Keep new wording here.
                start=len(out["decisions"])
                for b in data:
                    out["decisions"].append({k:v if k!="text" or panel=="diagnostic" else ""
                                              for k,v in b.items() if k not in ("mode","decision","changed")})
            for n,(r,b) in enumerate(zip(data,baseline,strict=True)):
                pair=out["decisions"][start+n]
                pair[mode]=r["decision"]
                pair[mode+"_changed"]=r["changed"]
                if any(r[k]!=b[k] for k in r if k not in ("mode","decision","changed")):
                    raise ValueError("Different interventions saw different inputs")
            groups={"all":list(range(len(data)))}
            for i,r in enumerate(data):
                for field in ("family","phase"):
                    if r[field]:
                        groups.setdefault(field+"/"+r[field],[]).append(i)
                if panel=="diagnostic":
                    groups.setdefault("role/"+("a" if r["case"].endswith("/"+r["target"]) else "b"),[]).append(i)
            for group,indices in groups.items():
                tag=dict(panel=panel,mode=mode,subset=group)
                selected=[data[i] for i in indices]
                out["scores"].append(dict(**tag,**counts(selected)))
                if mode!="original" and panel!="archive":
                    out["changes"].append(dict(**tag,
                        exact_gain=sum(right(data[i]) and not right(baseline[i]) for i in indices),
                        exact_loss=sum(right(baseline[i]) and not right(data[i]) for i in indices),
                        recovered=sum(data[i]["expected"]=="W" and data[i]["changed"] and
                                      not baseline[i]["changed"] for i in indices),
                        lost=sum(data[i]["expected"]=="W" and baseline[i]["changed"] and
                                 not data[i]["changed"] for i in indices)))
    return out


def save(out=ROOT):
    out.mkdir(parents=True,exist_ok=True)
    for name,rows in tables().items():
        with (out/f"{name}.csv").open("w",encoding="utf8",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


if __name__=="__main__":
    save()
