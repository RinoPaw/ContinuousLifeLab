"""Aggregate developmental rewiring; retain paired outcomes and coverage."""
import json,csv
from pathlib import Path
import numpy as np
from develop_credit import MODES
out=Path("develop_report");out.mkdir(exist_ok=True);rows=[];agg=[]
for world in ("polarity","momentum"):
    for mode in MODES:
        rr=[];missing=[];failed=[]
        for seed in range(3,8):
            p=Path("rewire_validation")/f"{world}_{mode}_s{seed}.json"
            if not p.exists():missing.append(seed);continue
            r=json.loads(p.read_text());rows.append(r)
            if r["failure"] is not None or r["completed"]!=48000:failed.append(seed);continue
            rr.append(r)
        q=dict(world=world,mode=mode,n=len(rr),missing=missing,failed=failed)
        if rr:
            for k in rr[0]["checkpoints"]["48000"]:q[k]=float(np.mean([r["checkpoints"]["48000"][k] for r in rr]))
            q["each_roll8"]=[r["checkpoints"]["48000"]["roll8"] for r in rr]
            if world=="polarity":q["each_acc12"]=[r["checkpoints"]["48000"]["acc_g12"] for r in rr]
            for t in (12000,24000,32000):
                q[f"t{t}_roll8"]=float(np.mean([r["checkpoints"][str(t)]["roll8"] for r in rr]))
                if world=="polarity":q[f"t{t}_acc12"]=float(np.mean([r["checkpoints"][str(t)]["acc_g12"] for r in rr]))
            for k in ("null_energy_fraction","null_energy_cv","out_degree_sd","lesion_abs_cv","lesion_base_mse"):
                q[k]=float(np.mean([r["after"][k] for r in rr]))
            q["mean_overlap_initial"]=float(np.mean([r["events"][-1]["overlap_initial"] if r["events"] else 128 for r in rr]))
            if world=="momentum":
                for k in rr[0]["after"]["h8"]:q["h8_"+k]=float(np.mean([r["after"]["h8"][k] for r in rr]))
        agg.append(q)
        print(json.dumps(q,allow_nan=False),flush=True)
(out/"summary.json").write_text(json.dumps(agg,indent=2,allow_nan=False))
fields=list(dict.fromkeys(k for q in agg for k in q))
with (out/"summary.csv").open("w",newline="") as f:
    writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(agg)
print("RUNS",len(rows),"COMPLETE",sum(r["failure"] is None and r["completed"]==48000 for r in rows),"STEPS",sum(r["completed"] for r in rows),"EVENTS",sum(len(r["events"]) for r in rows))
