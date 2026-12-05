"""Aggregate context experiments with per-seed coverage and frozen transient metrics."""
import sys,json,csv
from pathlib import Path
import numpy as np
folder=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True)
rows=[json.loads(p.read_text()) for p in sorted(folder.glob("*.json"))]
groups=[];curves=[]
for world,mode,dwell in sorted({(r["world"],r["mode"],r["dwell"]) for r in rows}):
    selected=[r for r in rows if (r["world"],r["mode"],r["dwell"])==(world,mode,dwell)]
    rr=[r for r in selected if r["failure"] is None and r["completed"]==r["steps"] and str(r["steps"]) in r["checkpoints"]]
    q=dict(world=world,mode=mode,dwell=dwell,n=len(rr),failed=[r["seed"] for r in selected if r not in rr],seeds=[r["seed"] for r in rr])
    if rr:
        end=[r["checkpoints"][str(r["steps"])] for r in rr]
        for k in end[0]:q[k]=float(np.mean([x[k] for x in end]))
        q["each_worst_roll8"]=[x["worst_roll8"] for x in end]
        if world=="polarity":q["each_min_acc"]=[x["min_acc"] for x in end]
        for start,end0 in ((0,1),(1,0)):
            for label,sw in (("steady",0),("switch",1)):
                arr=np.array([r["transient"][f"{start}_{sw}"]["mse"] for r in rr])
                for t in range(32):curves.append(dict(world=world,mode=mode,dwell=dwell,start=start,kind=label,tick=t+1,mse=float(arr[:,t].mean())))
                for lo,hi in ((0,4),(4,8),(8,16),(16,32)):q[f"{label}{start}_{lo+1}_{hi}"]=float(arr[:,lo:hi].mean())
    groups.append(q);print(json.dumps(q,allow_nan=False),flush=True)
(out/"summary.json").write_text(json.dumps(groups,indent=2,allow_nan=False))
(out/"transient.json").write_text(json.dumps(curves,indent=2,allow_nan=False))
for name,data in (("summary",groups),("transient",curves)):
    keys=list(dict.fromkeys(k for r in data for k in r))
    with (out/(name+".csv")).open("w",newline="") as f:
        wr=csv.DictWriter(f,fieldnames=keys);wr.writeheader();wr.writerows(data)
print("RUNS",len(rows),"COMPLETE",sum(q["n"] for q in groups),"TRANSITIONS",sum(r["completed"] for r in rows),flush=True)
