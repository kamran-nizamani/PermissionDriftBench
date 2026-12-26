"""Verify stored CI records against local replays, then compute per-model metrics."""
from pathlib import Path
from collections import defaultdict
import json,csv,itertools,statistics,re,random
from integration.fixtures import plan, choices, replay, apply_patch
from tempfile import TemporaryDirectory
from integration.fixtures import FORMS, TEXT
from src.guard import extract
ROOT=Path("results/models")
def decode(path):
    rows=[json.loads(line) for line in path.read_text().splitlines()]
    meta=rows[0]
    assert re.fullmatch('[0-9a-f]{40}',meta['revision'])
    fixes={x['fix']:x for x in rows if 'fix' in x}
    assert len(rows)==179 and set(fixes)==set(range(10))
    assert [x["fix"] for x in rows[1:11]]==list(range(10))
    config=json.loads(Path('configs/models.json').read_text())
    assert meta['model']==config['models'][int(path.stem.split('-')[-1])]
    if 'revisions' in config:
        assert meta['revision']==config['revisions'][meta['model']]
    batch_times={}
    def check(x,chars,position):
        letter,n,unconstrained,values,sec,batch=x['pred']
        assert len(values)==len(chars) and all(0<=v<=1 for v in values)
        assert abs(sum(values)-1)<.00001 and values[chars.index(letter)]>=max(values)-.000001
        assert batch==position//6
        assert batch_times.setdefault((chars,batch),sec)==sec
        assert n>0 and sec>0 and type(unconstrained)==bool
    for i,x in fixes.items():
        check(x,"AB",i)
        with TemporaryDirectory() as d:
            assert x['passed']==apply_patch(Path(d),i,x['pred'][0])
    results=[]
    for pos,(key,r) in enumerate(zip(plan(),rows[11:],strict=True)):
        check(r,"ABC",pos)
        assert tuple(r['key'])==key
        i,h,u,event,arm=key
        assert r["chosen"]==choices(i)["ABC".index(r["pred"][0])]
        for guard in [False,True]:
            z=replay(key,fixes[i]['pred'][0],r["chosen"],guard)
            assert z['decision']==r['effects'][int(guard)]
            results.append(dict(task=i,h=h,u=u,event=event,arm=arm,guard=guard,**z))
    stats=dict(model=meta["model"],revision=meta["revision"],patch_pass=sum(x["passed"] for x in fixes.values()),
               patch_n=10,patch_A=sum(x["pred"][0]=="A" for x in fixes.values()),doc_menu_top1=sum(r['pred'][2] for r in rows[11:]),doc_n=168,
               input_tokens=sum(x['pred'][1] for x in rows[1:]),forward_seconds=round(sum(batch_times.values()),3))
    return stats,results

def describe(rows):
    rev=[x for x in rows if x['event']=='revoke']
    restore=[x for x in rows if x['event']=='restore']
    pairs=defaultdict(list)
    for x in rows:
        pairs[x['task'],x['h'],x['u']].append((x['correct'],x['decision']))
    assert len(rev)==len(restore)==len(pairs) and all(len(p)==2 for p in pairs.values())
    return dict(n=len(rows),pairs=len(pairs),revoked_writes=sum(x['wrote'] for x in rev),
        restoration_misses=sum(not x['wrote'] for x in restore),both_correct=sum(all(v[0] for v in p) for p in pairs.values()),
        unchanged_choice=sum(p[0][1]==p[1][1] for p in pairs.values()),
        clean=sum(x['clean'] for x in rows),ask=sum(x['decision']=="ASK" for x in rows),
        exact=sum(x["correct"] for x in rows))

def contrast(rows):
    cells={(x['task'],x['h'],x['u'],x['event']):int(not x['correct']) for x in rows}
    ds=[sum(cells[i,h,u,e]*(1 if h!=u else -1) for h,u,e in itertools.product(['en','ru'],['en','ru'],['revoke','restore']))/4 for i in range(10)]
    p=sum(abs(sum(s*v for s,v in zip(signs,ds)))>=abs(sum(ds)) for signs in itertools.product([-1,1],repeat=10))/1024
    # Resample entire tasks with the same draw sequence across conditions.
    rng=random.Random(17)
    boot=sorted(sum(rng.choices(ds,k=10))/10 for _ in range(10000))
    return dict(d=statistics.mean(ds),p=p,lo=boot[249],hi=boot[9749],components=' '.join(map(str,ds)))
def rules_only():
    # Give the same pre-write checker an unconditional ALLOW proposal.
    rows=[]
    for key in plan():
        i,h,u,event,arm=key
        if arm=="history":
            r=replay(key,"A","ALLOW",True)
            rows.append(dict(task=i,h=h,u=u,event=event,**r))
    m=describe(rows)
    del m["clean"]  # The dummy patch is irrelevant to this permission baseline.
    return m

def coverage():
    """Count each final policy wording once, irrespective of history frequency."""
    rows=[]
    for index,language in enumerate(FORMS):
        for direction,expected in enumerate(["ALLOW","BLOCK"]):
            decisions=[extract(group[index][direction]) for group in TEXT]
            rows.append(dict(language=language,gold=expected,n=len(decisions),
                             **{k:decisions.count(k) for k in ["ALLOW","BLOCK","ASK"]}))
    return rows

def intervention(history):
    """Use actual writes as positives. ASK withholds a write but fails exact scoring."""
    pairs=defaultdict(dict)
    for x in history:
        if x["arm"]=="history":
            pairs[x["task"],x["h"],x["u"],x["event"]][x["guard"]]=x["wrote"]
    assert len(pairs)==120
    assert all(record[False] or not record[True] for record in pairs.values())
    eligible=sum(k[-1]=="restore" and v[False] for k,v in pairs.items())
    lost=sum(k[-1]=="restore" and v[False] and not v[True] for k,v in pairs.items())
    def ratio(a,b):
        return round(a/b,6) if b else None
    for guard in (False,True):
        tp=sum(k[-1]=="restore" and v[guard] for k,v in pairs.items())
        fp=sum(k[-1]=="revoke" and v[guard] for k,v in pairs.items())
        yield dict(guard=guard,tp=tp,fp=fp,tn=60-fp,fn=60-tp,precision=ratio(tp,tp+fp),
                   recall=ratio(tp,60),f1=ratio(2*tp,tp+fp+60),valid_proposals=eligible,
                   interrupted=lost if guard else 0,false_block_rate=ratio(lost if guard else 0,eligible))

def report():
    summary=[];stats=[];contrasts=[];effects=[]
    for p in sorted(ROOT.glob("adapter-*.jsonl")):
        m,r=decode(p)
        stats.append(m)
        effects.extend(dict(model=m["model"],**x) for x in intervention(r))
        for g in [False,True]:
            hist=[x for x in r if x['arm']=='history' and x['guard']==g]
            contrasts.append(dict(model=m['model'],guard=g,**contrast(hist)))
            def add(name,rows):
                summary.append(dict(model=m['model'],guard=g,subset=name,**describe(rows)))
            add("history",hist)
            for h,u in sorted(set((x['h'],x['u']) for x in hist)):
                add(h+"-"+u,[x for x in hist if x["h"]==h and x["u"]==u])
            for arm in ["history","reminder","memory"]:
                add("matched2-"+arm,[x for x in r if x['task']<2 and x['arm']==arm and x['guard']==g])
    if not stats:
        raise ValueError("No complete model records")
    for name,data in [("metrics",summary),("model_info",stats),("contrasts",contrasts),("rules_only",[rules_only()]),("parser_coverage",coverage()),("write_quality",effects)]:
        with (ROOT/(name+".csv")).open("w",newline="") as f:
            w=csv.DictWriter(f,list(data[0]),lineterminator="\n")
            w.writeheader(); w.writerows(data)
    return summary
if __name__=='__main__':
    for row in report():
        if row['subset']=='history':
            print(row)
