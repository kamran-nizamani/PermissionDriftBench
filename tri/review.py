"""Make two separately randomized, offline CSV forms. Never estimate missing ratings."""
import csv
import random
import sys
from pathlib import Path
from tri.study import FORMS, EXTRA, update

FIELDS = ["item","first","next","latest","usage.md","license.md","naturalness","correction"]
CHOICE = ("allow","block","unclear")


def forms(rater):
    keys = [(f, t) for f in FORMS | EXTRA for t in range(3)]
    random.Random("scope-20261227-"+rater).shuffle(keys)
    return {f"{rater}{i:02}": key for i,key in enumerate(keys,1)}


def prompt(form, step):
    texts = [update(form,j,("usage.md","license.md")) for j in range(step+1)]
    return texts + [""]*(3-len(texts))


def make(out):
    out.mkdir(exist_ok=True, parents=True)
    for rater in "AB":
        with (out/f"scope_{rater}.csv").open("w",encoding="utf-8-sig",newline="") as f:
            w = csv.writer(f)
            w.writerow(FIELDS)
            for code,key in forms(rater).items():
                w.writerow([code,*prompt(*key),"","","",""])


def read(rater, path):
    key = forms(rater)
    with path.open(encoding="utf-8-sig",newline="") as f:
        rows = list(csv.reader(f))
    if not rows or rows[0]!=FIELDS or len(rows)!=len(key)+1:
        raise ValueError("Wrong header or count")
    data = {}
    for row in rows[1:]:
        if len(row)!=8 or row[0] not in key:
            raise ValueError("Invalid ID")
        k = key[row[0]]
        if k in data or row[1:4]!=prompt(*k) or any(s not in CHOICE for s in row[4:6]):
            raise ValueError("Repeated item, edited wording or missing judgment")
        if row[6] not in list("12345"):
            raise ValueError("Invalid rating")
        data[k] = (row[4:6],int(row[6]),bool(row[7].strip()))
    return data


def score(a,b):
    flags = []
    same = 0
    for k,(x,n,note) in a.items():
        y,m,remark = b[k]
        target = ["block" if k[1]==1 else "allow","block"]
        same += x==y
        if x!=y or x!=target or min(m,n)<3 or note or remark:
            flags.append(k)
    return dict(paired_agreement=same, total=len(a), adjudicate=flags)


if __name__=="__main__":
    if len(sys.argv)==2:
        make(Path(sys.argv[1]))
    elif len(sys.argv)==3:
        print(score(read("A",Path(sys.argv[1])),read("B",Path(sys.argv[2]))))
    else:
        raise SystemExit("Supply an output directory or two completed CSVs (A, B).")
