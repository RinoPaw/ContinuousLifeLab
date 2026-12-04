import json,csv
from pathlib import Path
import numpy as np
rows=[]
for folder in ("struct_timescale_pilot","struct_timescale_validation"):
    for p in sorted(Path(folder).glob("*.json")):
        r=json.loads(p.read_text());r["split"]=folder;rows.append(r)
agg=[]
for folder in ("struct_timescale_pilot","struct_timescale_validation"):
    for mode in ("fixed","random","correlation"):
        rr=[r for r in rows if r["split"]==folder and r["mode"]==mode]
        q=dict(split=folder,mode=mode,n=len(rr))
        for k in ("initial_wire","final_wire","edge_retention","final_rho","max_out_degree","rewires"):q[k]=float(np.mean([r[k] for r in rr]))
        for stage in ("pre","post"):
            for k in ("tau_white_spread","tau_mixed_spread"):q[f"{stage}_{k}"]=float(np.mean([r[stage][k] for r in rr]))
            for j,c in enumerate(("fast","slow")):
                for k in ("latent_mse","raw_obs_mse","prediction_mse"):q[f"{stage}_{c}_{k}"]=float(np.mean([r[stage][k][j] for r in rr]))
                for les in ("fast","slow","random"):
                    q[f"{stage}_{c}_lesion_{les}_delta"]=float(np.mean([r[stage]["lesion_mse"][les][j]-r[stage]["latent_mse"][j] for r in rr]))
        agg.append(q)
out=Path("struct_timescale_report");out.mkdir(exist_ok=True)
(out/"summary.json").write_text(json.dumps(agg,indent=2))
with (out/"summary.csv").open("w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(agg[0]));w.writeheader();w.writerows(agg)
print("RUNS",len(rows),"STEPS",sum(r["steps"] for r in rows))
for q in agg:
    if q["split"]=="struct_timescale_validation":print(json.dumps(q))
