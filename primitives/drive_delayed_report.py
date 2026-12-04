import json,csv
from pathlib import Path
import numpy as np
from comp_primitives import init,pred,grad,make_data,target,held
r=np.random.default_rng(10)
for mode in ("dense","gate"):
    w=init(r,mode);x,a=make_data(r,64,True);assert not held(x,a).any()
    y=target(x,a,"nonlinear");g=grad(w,x,a,y,mode)
    for j,v in enumerate(w):
        for idx in list(np.ndindex(v.shape))[:5]:
            old=v[idx];v[idx]=old+1e-6;up=np.mean((pred(w,x,a,mode)-y)**2);v[idx]=old-1e-6;dn=np.mean((pred(w,x,a,mode)-y)**2);v[idx]=old
            assert abs((up-dn)/2e-6-g[j][idx])<1e-8
print("PASS composition gradients and train holdout")
rr=[json.loads(p.read_text()) for p in Path("drive_delayed_validation").glob("*.json")]
agg=[]
for diff,mode in sorted({(r["difficulty"],r["mode"]) for r in rr}):
    rows=[r for r in rr if (r["difficulty"],r["mode"])==(diff,mode)]
    q=dict(difficulty=diff,mode=mode,n=len(rows))
    for k in ("mean_reward","late_reward","mechanism_gain","pre_utility_brier"):q[k]=float(np.mean([r[k] for r in rows]))
    for k in ("pre_utility_share","late_share"):q[k]=np.mean([r[k] for r in rows],axis=0).tolist()
    agg.append(q);print(json.dumps(q))
out=Path("drive_delayed_report");out.mkdir(exist_ok=True)
(out/"summary.json").write_text(json.dumps(agg,indent=2))
with (out/"summary.csv").open("w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(agg[0]));w.writeheader();w.writerows(agg)
