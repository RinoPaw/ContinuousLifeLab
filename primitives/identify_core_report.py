import json,csv
from pathlib import Path
import numpy as np
rows=[]
for split in ("pilot","validation"):
    for p in sorted(Path("identify_"+split).glob("*.json")):
        r=json.loads(p.read_text());r["split"]=split;rows.append(r)
agg=[]
for split in ("pilot","validation"):
    rr=[r for r in rows if r["split"]==split]
    for mode,inf,vis in sorted({(r["mode"],r["inference"],r["visibility"]) for r in rr}):
        group=[r for r in rr if (r["mode"],r["inference"],r["visibility"])==(mode,inf,vis)]
        q=dict(split=split,mode=mode,inference=inf,visibility=vis,n=len(group),observed=float(np.mean([r["observed"] for r in group])))
        for t in ("0","1000","2400","4000"):
            for k in group[0]["checkpoints"][t]:
                q[f"t{t}_{k}"]=float(np.mean([r["checkpoints"][t][k] for r in group]))
        q["each_mse2"]=[r["checkpoints"]["4000"]["mse2"] for r in group]
        agg.append(q)
out=Path("identify_report");out.mkdir(exist_ok=True)
(out/"summary.json").write_text(json.dumps(agg,indent=2))
with (out/"summary.csv").open("w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(agg[0]));w.writeheader();w.writerows(agg)
print("RUNS",len(rows),"ticks",sum(r["steps"] for r in rows),"observed",sum(r["observed"] for r in rows))
for r in agg:
    if r["split"]=="validation":
        print(r["mode"],r["inference"],r["visibility"],r["n"],"mse2 0/1000/2400/4000",*[round(r[f"t{t}_mse2"],5) for t in (0,1000,2400,4000)],"state/1/4/8",*[round(r["t4000_"+k],5) for k in ("state_mse","mse1","mse4","mse8")],"regret/offset/random",*[round(r["t4000_"+k],5) for k in ("plan_regret","shuffled_regret","random_regret")])
