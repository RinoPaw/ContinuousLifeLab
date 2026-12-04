"""Summarize matched factor comparisons; keep previously published baselines separate."""
import json,csv
from pathlib import Path
import numpy as np
out=Path("factor_report");out.mkdir(exist_ok=True)
groups=[]
def collect(label,world,folder,pattern,seeds,steps,source):
    rows=[];missing=[];failed=[]
    for seed in seeds:
        p=Path(folder)/pattern.format(world=world,seed=seed)
        if not p.exists():missing.append(seed);continue
        r=json.loads(p.read_text())
        if r.get("failure") is not None or r.get("completed",r["steps"])!=steps or str(steps) not in r["checkpoints"]:
            failed.append(seed);continue
        rows.append(r)
    q=dict(label=label,world=world,source=source,steps=steps,n=len(rows),missing=missing,failed=failed)
    if rows:
        for k in rows[0]["checkpoints"][str(steps)]:
            q[k]=float(np.mean([r["checkpoints"][str(steps)][k] for r in rows]))
        q["each_roll8"]=[r["checkpoints"][str(steps)]["roll8"] for r in rows]
        if world=="polarity":q["each_acc12"]=[r["checkpoints"][str(steps)]["acc_g12"] for r in rows]
        for k in ("params","trace_scalars","clip_count","peak_preclip_norm","aux_forward_steps","seconds"):
            if k in rows[0]:q[k]=float(np.mean([r[k] for r in rows]))
        if "clip_count" in rows[0]:q["each_clip_count"]=[r["clip_count"] for r in rows]
    groups.append(q)
    print(label,world,steps,"n",len(rows),"missing",missing,"failed",failed,"roll1/4/8",*[round(q.get("roll"+str(t),-1),6) for t in (1,4,8)],"acc12",round(q.get("acc_g12",-1),6),"each",q.get("each_roll8"),"clips",q.get("each_clip_count"),flush=True)
for w in ("polarity","momentum"):
    collect("dense_global",w,"compressed_validation","{world}_rtrl_s{seed}.json",range(3,8),48000,"previous")
    collect("sparse_local",w,"topology_validation","{world}_random_rtrl_s{seed}.json",range(3,8),48000,"previous")
    for c in ("dense_local","sparse_global","clip_random","clip_modular"):
        collect(c,w,"factor_validation","{world}_"+c+"_s{seed}.json",range(3,8),48000,"new")
    for c in ("random","modular"):
        collect("unclipped_"+c,w,"topology_validation","{world}_"+c+"_snap2_s{seed}.json",range(3,8),48000,"previous")
    collect("wide_local",w,"factor_wide_pilot","{world}_wide_local_s{seed}.json",range(3),12000,"new_pilot")
    collect("dense_global_pilot",w,"compressed_pilot","{world}_rtrl_s{seed}.json",range(3),12000,"previous")
    collect("sparse_local_pilot",w,"topology_pilot","{world}_random_rtrl_s{seed}.json",range(3),12000,"previous")
for h in (1,4):
    collect("aux_h"+str(h),"momentum","rollout_validation","{world}_h"+str(h)+"_s{seed}.json",range(3,8),48000,"new")
(out/"summary.json").write_text(json.dumps(groups,indent=2,allow_nan=False))
fields=list(dict.fromkeys(k for q in groups for k in q))
with (out/"summary.csv").open("w",newline="") as f:
    writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(groups)
