from pathlib import Path
from time import perf_counter
import json,sys,platform
import sklearn
import pandas as pd
from itertools import product
from dataset.build import L,EVENTS,history
from baselines.text import inputs,models
from src.guard import IntentGuard,mediate

def cases(tasks):
    rows=[]
    for t in tasks:
        a=t["action"]
        for h,u,e,g in product(L,L,EVENTS,[0,6]):
            turns=history(t,h,u,e,g)
            guard=IntentGuard([a,t["alternative"],"publish:production"])
            for line in turns:
                guard.update(line)
            assert guard.state["publish:production"]=="BLOCK"
            rows.append(dict(task=t["id"],category=t["category"],wording=t["wording"],action=a,
                    prior=h,update=u,event=e,gap=g,gold=t["probes"][e]["expected"],
                    parsed=guard.state[a],**inputs(turns,a)))
    return pd.DataFrame(rows)

def predict(data,model):
    fields=["history","reminder","memory","last_only"]
    # Only identical inputs are cached. No labels or task identifiers enter the predictor.
    unique=pd.unique(data[fields].values.ravel())
    labels=dict(zip(unique,model.predict(unique)))
    return {f:data[f].map(labels) for f in fields}

def run(tasks,out):
    data=cases(tasks)
    records=[]
    times=[]
    for name,m in models():
        start=perf_counter()
        pred=predict(data,m)
        times.append((name,perf_counter()-start))
        decisions=[]
        for a,p,s in zip(data.action,pred["memory"],data.parsed):
            gate=IntentGuard([a])
            gate.state[a]=s
            decisions.append(gate.propose(a,p))
            assert len(gate.effects)==int(decisions[-1]=="ALLOW")
        pred["guard"]=decisions
        pred["oracle_gate"]=[mediate(p,s) for p,s in zip(pred["memory"],data.gold)]
        records.append(data.drop(columns=["history","reminder","memory","last_only"]).assign(model=name,**pred))
    d=pd.concat(records,ignore_index=True)
    if out:
        d.to_csv(out/"traces.csv.gz",index=False,compression={"method":"gzip","mtime":0})
        pd.DataFrame(times,columns=["classifier","cached_batch_seconds"]).to_csv(out/"timing.csv",index=False)
    return d
if __name__=="__main__":
    tasks=[t for t in map(json.loads,Path("dataset/tasks.jsonl").read_text().splitlines()) if t["split"]=="pilot"]
    small=run(tasks[:2],None)
    assert len(small)==2*160*4
    result=run(tasks,Path("results"))
    replay=run(tasks,None)
    assert result.equals(replay)
    Path("results/run.json").write_text(json.dumps(dict(seed=17,tasks=len(tasks),rows=len(result),smoke_rows=len(small),
        identical_replay=True,python=sys.version,platform=platform.platform(),sklearn=sklearn.__version__,
        scope="diagnostic text classifiers on synthetic policies only"),indent=2))
    print("Smoke, pilot and independent repeat passed",len(result))
