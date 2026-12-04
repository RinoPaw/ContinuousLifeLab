from pathlib import Path
import json,csv
import numpy as np
root=Path("saturation_results")
rows=[]
for p in sorted(root.glob("*/summary.json")):
    s=json.loads(p.read_text())
    with (p.parent/"steps.csv").open() as f:
        raw=list(csv.DictReader(f))
    early=[r for r in raw if 3000<int(r["choice"])<=3200 and r["fam"]=="1" and r["correct"]=="1" and float(r["p_selected"])<.1]
    s["rare_correct_n"]=len(early)
    s["rare_correct_median_multiplier"]=float(np.median([float(r["score_multiplier"]) for r in early])) if early else None
    s["rare_correct_median_score"]=float(np.median([float(r["score_norm"]) for r in early])) if early else None
    rows.append(s)
out=[]
for name in ("exact","switch_unscaled","unscaled","floor"):
    rr=[r for r in rows if r["variant"]==name]
    d={"variant":name,"n":len(rr),"revision":sum(r["revision"] is not None for r in rr)}
    for k in ("A1","A3","A6","B1","B3","B6"):d[k]=float(np.mean([r["post"][k] for r in rr]))
    d["rare_correct_n"]=sum(r["rare_correct_n"] for r in rr)
    d["rare_correct_median_multiplier_by_seed"]=[r["rare_correct_median_multiplier"] for r in rr]
    d["rare_correct_median_score_by_seed"]=[r["rare_correct_median_score"] for r in rr]
    out.append(d)
(root/"aggregate.json").write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=2))
