"""Aggregate topology results, including incomplete and failed seeds."""
import json,csv
from pathlib import Path
import numpy as np
from topology_credit import TOPOS,MODES
out=Path("topology_report");out.mkdir(exist_ok=True);agg=[];allrows=[]
for split,steps,seeds in [("pilot",12000,range(3)),("validation",48000,range(3,8))]:
    for world in ("polarity","momentum"):
        for topo in TOPOS:
            for mode in MODES:
                rr=[];failed=[];missing=[]
                for s in seeds:
                    p=Path("topology_"+split)/f"{world}_{topo}_{mode}_s{s}.json"
                    if not p.exists():missing.append(s);continue
                    r=json.loads(p.read_text());allrows.append(r)
                    if r["failure"] is not None or r["completed"]!=steps:failed.append([s,r["completed"]]);continue
                    rr.append(r)
                q=dict(split=split,world=world,topo=topo,mode=mode,n=len(rr),failed=failed,missing=missing)
                if rr:
                    for key in ("params","prior_support","posterior_support","actual_trace_scalars"):q[key]=float(np.mean([r[key] for r in rr]))
                    for key in rr[0]["checkpoints"][str(steps)]:q[key]=float(np.mean([r["checkpoints"][str(steps)][key] for r in rr]))
                    for key in rr[0]["division"]:q[key]=float(np.mean([r["division"][key] for r in rr]))
                    q["each_roll8"]=[r["checkpoints"][str(steps)]["roll8"] for r in rr]
                    if world=="polarity":q["each_acc12"]=[r["checkpoints"][str(steps)]["acc_g12"] for r in rr]
                agg.append(q)
                print(split,world,topo,mode,"n",len(rr),"fail",failed,"missing",missing,"support",round(q.get("posterior_support",0),1),"roll8",round(q.get("roll8",-1),5),"acc12",round(q.get("acc_g12",-1),5),"decode io/mem",round(q.get("io_decode",-1),4),round(q.get("mem_decode",-1),4),"lesion intact/io/mem8",*[round(q.get(k+"_lesion_mse",-1),4) for k in ("intact","io","mem8")])
(out/"summary.json").write_text(json.dumps(agg,indent=2))
keys=list(dict.fromkeys(k for r in agg for k in r))
with (out/"summary.csv").open("w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(agg)
print("RUNS",len(allrows),"COMPLETED",sum(r["failure"] is None and r["completed"]==r["steps"] for r in allrows),"ATTEMPTED_STEPS",sum(r["completed"] for r in allrows))
