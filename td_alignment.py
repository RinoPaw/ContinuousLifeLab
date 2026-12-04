import csv,json
from pathlib import Path
import numpy as np
root=Path("calibrated_v2")
groups={}
for p in sorted(root.glob("*/steps.csv")):
    with p.open() as f: r=list(csv.DictReader(f))
    g=p.parent.name.rsplit("_s",1)[0]
    row=dict(loss=float(-np.mean([float(x["reward"]) for x in r])),exhaust=int(r[-1]["exhaust"]))
    v=np.array([float(x["value"]) for x in r]); td=np.array([float(x["td"]) for x in r])
    m=np.array([int(x["material"]) for x in r]);forced=np.array([int(x["forced"]) for x in r])
    events={}
    for label,lo,hi in (("early",0,800),("late",1200,2000)):
        ix=[i for i in range(max(lo,6),hi-6) if m[i]==2 and (m[i-6:i+7]==2).sum()==1 and not forced[i-6:i+7].any()]
        events[label]={"n":len(ix),"value":v[np.array(ix,dtype=int)[:,None]+np.arange(7)].tolist(),"td":td[np.array(ix,dtype=int)[:,None]+np.arange(7)].tolist()}
    groups.setdefault(g,[]).append((row,events))
out={}
for g,runs in groups.items():
    x={"mean_loss":float(np.mean([r[0]["loss"] for r in runs])),"mean_exhaust":float(np.mean([r[0]["exhaust"] for r in runs]))}
    for phase in ("early","late"):
        v=[a for _,e in runs for a in e[phase]["value"]];d=[a for _,e in runs for a in e[phase]["td"]]
        x[phase]={"n":len(v),"value":np.mean(v,axis=0).tolist() if v else [],"td":np.mean(d,axis=0).tolist() if d else []}
    out[g]=x
Path("diagnostics/td_alignment.json").write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=2))
