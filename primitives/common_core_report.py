import json,csv
from pathlib import Path
import numpy as np
out=Path("common_report");out.mkdir(exist_ok=True)
rows=[]
for split in ("pilot","validation"):
    for p in sorted(Path("common_"+split).glob("*.json")):
        r=json.loads(p.read_text());r["split"]=split;rows.append(r)
agg=[]
for split in ("pilot","validation"):
    for mode in ("dense","gate"):
        for drive in ("reward","error","progress"):
            for H in (1,2):
                rr=[r for r in rows if (r["split"],r["mode"],r["drive"],r["H"])==(split,mode,drive,H)]
                q=dict(split=split,mode=mode,drive=drive,H=H,n=len(rr))
                for k in ("pre_reward","post_reward","mean_reward","predloss_pre","predloss_post","settle_ticks","plan_ticks","high_reward_count"):
                    q[k]=float(np.mean([r[k] for r in rr]))
                for k in ("pre_share","post_share"):
                    q[k]=np.mean([r[k] for r in rr],axis=0).tolist()
                for stage in range(3):
                    q["probe"+str(stage)]=np.mean([r["probes"][stage][1:] for r in rr],axis=0).tolist()
                q["first"]=[r["first_high_reward"] for r in rr];q["post_each"]=[r["post_reward"] for r in rr]
                agg.append(q)
(out/"summary.json").write_text(json.dumps(agg,indent=2))
with (out/"summary.csv").open("w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(agg[0]));w.writeheader();w.writerows(agg)
print("RUNS",len(rows),"steps",sum(r["steps"] for r in rows),"params",rows[0]["params"],"settle",sum(r["settle_ticks"] for r in rows),"plan",sum(r["plan_ticks"] for r in rows))
for r in agg:
    if r["split"]=="validation":
        print(r["mode"],r["drive"],r["H"],"noise/mech",round(r["pre_share"][1],4),round(sum(r["pre_share"][2:]),4),"pre",round(r["pre_reward"],4),"post",round(r["post_reward"],4),"total",round(r["mean_reward"],4),"probe0/1/2",*[np.round(r["probe"+str(i)],4).tolist() for i in range(3)],"first",r["first"],"post_each",np.round(r["post_each"],4))
