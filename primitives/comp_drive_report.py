import json,csv
from pathlib import Path
import numpy as np
def avg(rr,f):return float(np.mean([f(r) for r in rr]))
def collect(prefix,keys,make):
    rows=[]
    for split in ("pilot","validation"):
        rr=[json.loads(p.read_text()) for p in sorted(Path(prefix+"_"+split).glob("*.json"))]
        for k in sorted({tuple(r[x] for x in keys) for r in rr}):
            group=[r for r in rr if tuple(r[x] for x in keys)==k]
            q=dict(split=split,**dict(zip(keys,k)),n=len(group));q.update(make(group));rows.append(q)
    out=Path(prefix+"_report");out.mkdir(exist_ok=True)
    (out/"summary.json").write_text(json.dumps(rows,indent=2))
    with (out/"summary.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print(prefix,"runs",sum(r["n"] for r in rows))
    for r in rows:
        if r["split"]=="validation":print(json.dumps(r))
def comp(rr):
    return {**{k:avg(rr,lambda r:r["final"][k]) for k in ("seen","held","chain2","chain4","chain2_held_inside","chain4_held_inside")},"params":rr[0]["params"]}
def drive(rr):
    return {**{k:avg(rr,lambda r:r[k]) for k in ("mean_reward","late_reward","learning_curve_mean","mechanism_gain","noise_gain")},**{f"{k}_{i}":avg(rr,lambda r:r[k][i]) for k in ("early_share","late_share") for i in range(3)}}
collect("comp",("world","mode"),comp)
collect("drive",("difficulty","mode"),drive)
