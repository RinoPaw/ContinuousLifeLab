import json,csv
from pathlib import Path
import numpy as np
root=Path("sparse_results")
runs=[json.loads(p.read_text()) for p in root.glob("*/summary.json")]
rows=[]
for k in sorted({r["k"] for r in runs},reverse=True):
    rr=[r for r in runs if r["k"]==k]
    m=lambda v: float(np.mean(v))
    out={"k":k,"n":len(rr)}
    for phase in ("phase1","phase2"):
        for q in ("A1","A3","A6","B1","B3","B6"):
            out[phase+"_"+q]=m([r[phase][q] for r in rr])
    out["phase1_pass_95"]=sum(min(r["phase1"].values())>=.95 for r in rr)
    out["revision_success"]=sum(r["revision"] is not None for r in rr)
    for stage in ("pre","post"):
        for lag in (1,3,6):
            for name in ("cue","decision"):
                out[f"jaccard_{stage}_{lag}_{name}"]=m([r["support"][f"{stage}_{lag}"][name] for r in rr])
    for q in ("A6","B6"):
        for name in ("pre_pre","pre_post","post_pre","post_post"):
            out[f"{q}_swap_{name}"]=m([r["swaps"][name][q] for r in rr])
        for name in rr[0]["geometry"][q]:
            out[f"{q}_{name}"]=m([r["geometry"][q][name] for r in rr])
    for phase in (0,1):
        out[f"clip_{phase}"]=m([r["clip_fraction"][phase] for r in rr])
        out[f"R_update_{phase}"]=m([r["R_update_mean"][phase] for r in rr])
        for fam in (0,1):
            out[f"active_units_{phase}_{fam}"]=m([r["active_units"][phase][fam] for r in rr])
    rows.append(out)
with (root/"aggregate.csv").open("w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
(root/"aggregate.json").write_text(json.dumps(rows,indent=2))
print(json.dumps(rows,indent=2))
