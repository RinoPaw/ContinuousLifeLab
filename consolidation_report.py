import json,csv
from pathlib import Path
import numpy as np
from sparse_lab import Sparse,probe
from continual_lab import restore
keys=("X","R","b","A","a")
rows=[]
for p in sorted(Path("consolidation_results").glob("*/*/summary.json")):
    r=json.loads(p.read_text());b=Sparse(r["seed"],.9,32)
    with np.load(p.parent/"pre.npz") as f:pre={k:f[k] for k in keys}
    with np.load(p.parent/"post.npz") as f:post={k:f[k] for k in keys}
    for name,w in (("post_R_old",{**post,"R":pre["R"]}),("post_Xb_old",{**post,"X":pre["X"],"b":pre["b"]})):
        restore(b,w);r[name]=probe(b,r["seed"],1)
    rows.append(r)
out=[]
for name in ("rigid_lock","uniform_decay","surprise_unlock"):
    rr=[r for r in rows if r["variant"]==name];m=lambda vals:float(np.mean(vals))
    d=dict(variant=name,n=len(rr),pass95=sum(min(r["phase1"].values())>=.95 for r in rr),revision=sum(r["revision"] is not None for r in rr))
    for phase in ("phase1","phase2"):
        for k in ("A1","A3","A6","B1","B3","B6"):d[phase+"_"+k]=m([r[phase][k] for r in rr])
    for stage in ("pre","post"):
        for k in ("A","B"):d[stage+"_omega_X_"+k]=m([r["X_channel_omega"][stage][k] for r in rr])
        for k in keys:d[stage+"_omega_"+k]=m([r["omega"][stage][k]["mean"] for r in rr])
    for k in ("A6","B6"):
        for s in ("pre_pre","pre_post","post_pre","post_post"):d[k+"_"+s]=m([r["swaps"][s][k] for r in rr])
        for s in ("post_R_old","post_Xb_old"):d[k+"_"+s]=m([r[s][k] for r in rr])
        d[k+"_decode_post"]=m([r["geometry"][k]["decode_post"] for r in rr])
    out.append(d)
root=Path("consolidation_results")
(root/"aggregate.json").write_text(json.dumps(out,indent=2))
(root/"diagnostic_details.json").write_text(json.dumps(rows,indent=2))
with (root/"aggregate.csv").open("w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
print(json.dumps(out))
g=[json.loads(p.read_text()) for p in Path("sparse_gain_results").glob("*/summary.json")]
d={"n":len(g),"pass95":sum(min(r["phase1"].values())>=.95 for r in g),"revision":sum(r["revision"] is not None for r in g),**{phase+"_"+k:float(np.mean([r[phase][k] for r in g])) for phase in ("phase1","phase2") for k in ("A1","A3","A6","B1","B3","B6")}}
(Path("sparse_gain_results")/"aggregate.json").write_text(json.dumps(d,indent=2))
print("GAIN",json.dumps(d))
