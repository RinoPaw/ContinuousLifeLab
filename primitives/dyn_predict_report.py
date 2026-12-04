import json,csv
from pathlib import Path
import numpy as np
rows=[]
for folder in ("dyn_predict_pilot","dyn_predict_validation"):
    for p in sorted(Path(folder).glob("*.json")):
        r=json.loads(p.read_text());r["split"]=folder;rows.append(r)
agg=[]
for folder in ("dyn_predict_pilot","dyn_predict_validation"):
    for rho in (.5,.95):
        for mode in ("local","bptt"):
            for K in (1,5):
                rr=[r for r in rows if r["split"]==folder and (r["rho"],r["mode"],r["K"])==(rho,mode,K)]
                q=dict(split=folder,rho=rho,mode=mode,K=K,n=len(rr),rho_final=float(np.mean([r["spectral_radius"] for r in rr])),core_change=float(np.mean([r["core_change"] for r in rr])))
                for gap in (8,24,64):
                    for key,periods in (("seen",(5,10)),("interpolation",(6,8)),("extrapolation",(15,20))):
                        for metric in ("gap_mse","before_mse","recovery_mse","after_mse"):
                            q[f"{key}_{gap}_{metric}"]=float(np.mean([r["final"][f"{p}_{gap}"][metric] for r in rr for p in periods]))
                q["seen64_each"]=[float(np.mean([r["final"][f"{p}_64"]["gap_mse"] for p in (5,10)])) for r in rr]
                agg.append(q)
out=Path("dyn_predict_report");out.mkdir(exist_ok=True)
(out/"summary.json").write_text(json.dumps(agg,indent=2))
with (out/"summary.csv").open("w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(agg[0]));w.writeheader();w.writerows(agg)
print("RUNS",len(rows),"EXTERNAL",sum(r["external_ticks"] for r in rows),"SETTLING",sum(r["settling_ticks"] for r in rows),"OBSERVED",sum(r["observed_ticks"] for r in rows))
for q in agg:
    if q["split"]=="dyn_predict_validation":
        print(q["mode"],q["K"],q["rho"],"n",q["n"],"SEEN",*[round(q[f"seen_{g}_gap_mse"],4) for g in (8,24,64)],"UNSEEN64",round(q["interpolation_64_gap_mse"],4),round(q["extrapolation_64_gap_mse"],4),"BEFORE/RECOVER/AFTER",*[round(q[f"seen_64_{m}"],4) for m in ("before_mse","recovery_mse","after_mse")],"RHO",round(q["rho_final"],4),"EACH",*[round(v,4) for v in q["seen64_each"]])
