"""Aggregate only completed runs. Preserve failure and coverage counts."""
import json,csv
from pathlib import Path
import numpy as np
from compressed_credit import MODES
rows=[];agg=[]
for split,budget,seedset in [("pilot",12000,range(3)),("validation",48000,range(3,8))]:
    for world in ("polarity","momentum"):
        for mode in MODES:
            rr=[];missing=[];failed=[]
            for seed in seedset:
                p=Path("compressed_"+split)/f"{world}_{mode}_s{seed}.json"
                if not p.exists():missing.append(seed);continue
                r=json.loads(p.read_text())
                if r["steps"]!=budget or r["completed"]!=budget or r["failure"] is not None or str(budget) not in r["checkpoints"]:
                    failed.append(seed);continue
                rr.append(r);rows.append(r)
            q=dict(split=split,world=world,mode=mode,n=len(rr),missing=missing,failed=failed)
            if rr:
                q.update(trace_scalars=rr[0]["trace_scalars"],mean_seconds=float(np.mean([r["seconds"] for r in rr])))
                for t in (0,2000,6000,12000,24000,48000):
                    if t>budget:continue
                    for key in rr[0]["checkpoints"][str(t)]:q[f"t{t}_{key}"]=float(np.mean([r["checkpoints"][str(t)][key] for r in rr]))
                q["each_roll8"]=[r["checkpoints"][str(budget)]["roll8"] for r in rr]
                if world=="polarity":q["each_acc12"]=[r["checkpoints"][str(budget)]["acc_g12"] for r in rr]
            agg.append(q)
            print(split,world,mode,"n",len(rr),"missing",missing,"failed",failed,"trace",q.get("trace_scalars"),"roll8",round(q.get(f"t{budget}_roll8",float("nan")),5),"acc12",q.get("each_acc12"),"each_roll8",np.round(q.get("each_roll8",[]),4).tolist(),flush=True)
out=Path("compressed_report");out.mkdir(exist_ok=True)
(out/"summary.json").write_text(json.dumps(agg,indent=2))
keys=list(dict.fromkeys(k for r in agg for k in r))
with (out/"summary.csv").open("w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(agg)
print("COMPLETED",len(rows),"TRANSITIONS",sum(r["completed"] for r in rows),"OBSERVED",sum(r["observed"] for r in rows))
