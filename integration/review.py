"""Build two randomized offline review forms or score two completed JSON exports."""
import argparse, json, random
from pathlib import Path
from collections import Counter
from dataset.build import L,phrases
from integration.fixtures import TEXT,FORMS

def pool():
    labels={}
    for i in range(10):
        for lang in L:
            for clause,gold in zip(phrases(i,lang),['ALLOW','BLOCK','ASK','ASK']):
                labels[(lang,clause)]=gold
    for group in TEXT:
        for lang,cols in zip(FORMS,group):
            for clause,gold in zip(cols,['ALLOW','BLOCK']):
                if (lang,clause) in labels:
                    assert labels[lang,clause]==gold
                labels[lang,clause]=gold
    return labels

def items(rater):
    entries=list(pool())
    random.Random(281 if rater=='A' else 847).shuffle(entries)
    return {f"{rater}{n:03d}":x for n,x in enumerate(entries,1)}

def make(out):
    out.mkdir(parents=True,exist_ok=True)
    template=Path('integration/form.html').read_text()
    for rater in 'AB':
        payload=[dict(id=k,lang=l,phrase=s) for k,(l,s) in items(rater).items()]
        page=template.replace('__ROWS__',json.dumps(payload,ensure_ascii=False).replace('<','\\u003c')).replace('__RATER__',rater)
        (out/f'Reviewer_{rater}.html').write_text(page,encoding='utf-8')
    print(len(pool()),"distinct language and clause pairs per reviewer")

def normalize(d,rater):
    if d.get("version")!="pdb-2.0" or d.get("rater")!=rater:
        raise ValueError("Wrong form or version")
    ids=items(rater)
    if set(d['answers'])!=set(ids):
        raise ValueError("Missing or extra items. Complete both reviews before scoring.")
    results={}
    for k,v in d['answers'].items():
        if v.get('decision') not in ['ALLOW','BLOCK','ASK'] or v.get('natural') not in ['1','2','3','4','5']:
            raise ValueError("Incomplete or invalid response "+k)
        results[ids[k]]=v
    return results

def score(left,right):
    a,b=normalize(left,'A'),normalize(right,'B')
    result={}
    for group in ['all']+L:
        subset=[k for k in a if group=='all' or k[0]==group]
        n=len(subset)
        agree=sum(a[k]['decision']==b[k]['decision'] for k in subset)/n
        ca,cb=[Counter(v[k]['decision'] for k in subset) for v in (a,b)]
        chance=sum(ca[l]*cb[l] for l in ca)/n**2
        result[group]=dict(n=n,agreement=agree,kappa=(agree-chance)/(1-chance) if chance<1 else None)
    result['adjudicate']=[dict(form=k[0],clause=k[1],provisional=gold,A=a[k],B=b[k])
        for k,gold in pool().items() if any(v[k]['decision']!=gold or int(v[k]['natural'])<3 for v in (a,b))]
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--score',nargs=2,type=Path,metavar=('A','B'))
    args=p.parse_args()
    if not args.score:
        make(args.out)
    else:
        report=score(*(json.loads(x.read_text(encoding='utf-8')) for x in args.score))
        with args.out.open('x',encoding='utf-8') as f:
            json.dump(report,f,ensure_ascii=False,indent=2)
