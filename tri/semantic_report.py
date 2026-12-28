"""Regenerate diagnostic labels and paired counts without model libraries."""
import csv
import json
from collections import Counter
from pathlib import Path

from tri.intent_cases import PAIRS as FIXTURES
from tri.semantic import MODEL, REVISION, bank, queries, lexical, rank, mark, fingerprint

ROOT = Path("results/tri_semantic")
RUN = "52268598900"
COMMIT = "ee90e5521a15fe8eafd501d9a7a5ae131b274161"


def verify(header, rows):
    expected = dict(model=MODEL, revision=REVISION, seed=17, batch=16, dim=384,
                    corpus=fingerprint(), commit=COMMIT, run=RUN, torch="2.8.0+cpu",
                    transformers="4.56.2", hub="0.34.4")
    if any(header.get(k)!=v for k,v in expected.items()):
        raise ValueError("Unexpected source or corpus")
    if [r["id"] for r in rows] != [k for k,_,_ in queries()]:
        raise ValueError("Query mismatch")
    for r in rows:
        rank(r["scores"])


def verify_counts():
    """Match historical cases to the normalized strings including intended labels."""
    observed=Counter()
    with Path("results/tri_intent/decisions.csv").open(encoding="utf8") as f:
        for r in csv.DictReader(f):
            if r["panel"]!="diagnostic" or r["intent"]!="HOLD":
                continue
            names,=[pair for pair in FIXTURES if r["target"] in pair]
            observed[(mark(r["text"],names,r["target"]),r["expected"])]+=1
    expected=Counter({(t,g):4 for k,t,g in queries() if not k.startswith("contrast/")})
    if observed!=expected:
        raise ValueError("Original held cases did not group as expected")


def metrics(records):
    def count(gold, label):
        return sum(r["expected"]==gold and r["guess"]==label for r in records)
    return dict(n=len(records),grants=sum(r["expected"]=="W" for r in records),
                denied=sum(r["expected"]=="B" for r in records),
                review=sum(r["expected"]=="H" for r in records),
                true_yes=count("W","W"), false_yes=count("B","W"),
                denied_correct=count("B","B"), review_yes=count("H","W"),
                review_held=count("H","H"), abstain=sum(r["guess"]=="H" for r in records),
                exact=sum(r["expected"]==r["guess"] for r in records))


def paired_filter(primary, other, mentioned):
    """Post-hoc diagnostic only for tasks with at most one granted file."""
    if primary=="W" and (other!="B" or not mentioned):
        return "H"
    return primary


def scope_audit(decisions):
    # Compare both roles of the same message, never use the intended labels to filter.
    by_key={r["key"]:r for r in decisions if r["method"]=="e5" and r["rule"]=="one"}
    for key,r in by_key.items():
        message,pos=key.rsplit("/",1)
        other=by_key[message+"/"+str(1-int(pos))]["guess"]
        mentioned="TARGET" in r["text"]
        yield dict(panel=r["panel"],key=key,expected=r["expected"],original=r["guess"],
                   other=other,mentioned=int(mentioned),guess=paired_filter(r["guess"],other,mentioned))


def tables():
    header,*dense=map(json.loads,(ROOT/"e5.jsonl").read_text().splitlines())
    verify(header,dense)
    verify_counts()
    sparse=list(lexical())
    out={"examples":[dict(key=k,text=t,label=g) for k,t,g in bank()],
         "decisions":[], "scores":[], "pairs":[]}
    for method,rows in (("chars",sparse),("e5",dense)):
        for strict in (False,True):
            tag=dict(method=method,rule="three" if strict else "one")
            by_key={}
            for (k,t,g),r in zip(queries(),rows,strict=True):
                if k!=r["id"]:
                    raise ValueError(k)
                panel,language,phase,pos=k.split("/")
                guess,neighbor,similarity=rank(r["scores"],strict,mentioned="TARGET" in t)
                row=dict(**tag,panel=panel,variant=language,phase=phase,position=pos,
                         key=k,text=t,expected=g,guess=guess,nearest=neighbor,
                         similarity=f"{similarity:.7f}")
                by_key[k]=row
                out["decisions"].append(row)
            for panel in ("paraphrase","unclear","contrast"):
                records=[r for r in by_key.values() if r["panel"]==panel]
                out["scores"].append(dict(**tag,panel=panel,**metrics(records)))
            for language in ("en","sd","ur"):
                for phase in ("negation","reversal"):
                    key=f"contrast/{language}/{phase}"
                    positive,negative,sib1,sib2=[by_key[key+s]["guess"]
                                                for s in ("-0/0","-1/0","-0/1","-1/1")]
                    out["pairs"].append(dict(**tag,variant=language,phase=phase,
                        positive=positive,negative=negative,sibling_positive=sib1,sibling_negative=sib2,
                        both_correct=int(positive=="W" and negative=="B"),
                        unchanged=int(positive==negative),
                        sibling_false_yes=int(sib1=="W")+int(sib2=="W"),
                        all_correct=int(positive=="W" and negative==sib1==sib2=="B")))
    out["posthoc"]=list(scope_audit(out["decisions"]))
    return out


def save(destination=ROOT):
    for name,rows in tables().items():
        with (destination/f"{name}.csv").open("w",encoding="utf8",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


if __name__=="__main__":
    save()
