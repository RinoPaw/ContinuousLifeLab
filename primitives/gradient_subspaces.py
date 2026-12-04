"""Decompose W gradients by decoder row-space and its orthogonal complement.
Same frozen weights for all rules, initial and RTRL-trained checkpoints.
U is reported separately. No Adam update projection implied.
"""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import json
from pathlib import Path
import numpy as np
from compressed_credit import Credit,MODES
from online_credit import N,A,P,init,data,step,rng

def measure(seed,world,stage,steps=512):
    if stage=="init":w,C=init(seed)
    else:
        with np.load(Path("compressed_validation")/f"{world}_rtrl_s{seed}.npz") as f:w=[f["W"],f["U"]];C=f["C"]
    w=[x.astype("d") for x in w];C=C.astype("d")
    # Use orthogonal projector even for float32-stored decoder.
    Q=C.T@np.linalg.solve(C@C.T,C)
    a,o,m=data(seed,world,steps);z=o[0]@C
    cs={mode:Credit(mode,rng(seed,700+i),np.float64) for i,mode in enumerate(MODES)}
    blocks=("parallel","null","gate")
    def split(g):
        W=g[:N*N].reshape(N,N);par=Q@W
        return dict(parallel=par.ravel(),null=(W-par).ravel(),gate=g[N*N:])
    sums={mode:{b:[] for b in blocks} for mode in MODES};errors={mode:{b:[0.,0.,0.,0.] for b in blocks} for mode in MODES}
    counts=0
    for t in range(steps):
        old=z;z,p,f,g,e=step(w,C,z,a[t],o[t+1],m[t+1]);gr={mode:split(c.next(w,C,old,a[t],f,g,e,m[t+1])) for mode,c in cs.items()}
        if not m[t+1]:continue
        counts+=1
        for mode in MODES:
            for b in blocks:
                x=gr[mode][b];y=gr["rtrl"][b];v=errors[mode][b]
                v[0]+=float(x@y);v[1]+=float(x@x);v[2]+=float(y@y);v[3]+=float((x-y)@(x-y))
                if not sums[mode][b]:sums[mode][b].append(x.copy())
                else:sums[mode][b][0]+=x
    out={}
    for mode in MODES:
        out[mode]={}
        for b in blocks:
            dot,xx,yy,ee=errors[mode][b];x=sums[mode][b][0];y=sums["rtrl"][b][0];den=np.linalg.norm(x)*np.linalg.norm(y)
            out[mode][b]=dict(stream_cos=dot/(np.sqrt(xx*yy)+1e-30),relative_rmse=np.sqrt(ee/(yy+1e-30)),sum_cos=float(x@y/(den+1e-30)),ref_energy=yy,estimate_energy=xx)
    return dict(seed=seed,world=world,stage=stage,observed=counts,results=out)

if __name__=="__main__":
    rows=[measure(s,w,stage) for stage in ("init","trained_rtrl") for w in ("polarity","momentum") for s in range(3,8)]
    out=Path("topology_report");out.mkdir(exist_ok=True)
    (out/"gradient_subspaces.json").write_text(json.dumps(rows,indent=2,allow_nan=False))
    for stage in ("init","trained_rtrl"):
        for world in ("polarity","momentum"):
            rr=[r["results"] for r in rows if (r["stage"],r["world"])==(stage,world)]
            frac=[r["rtrl"]["null"]["ref_energy"]/(r["rtrl"]["null"]["ref_energy"]+r["rtrl"]["parallel"]["ref_energy"]) for r in rr]
            print(stage,world,"null W energy fraction",round(float(np.mean(frac)),4))
            for mode in MODES:
                print(mode,{b:[round(float(np.mean([r[mode][b][k] for r in rr])),4) for k in ("stream_cos","relative_rmse","sum_cos")] for b in ("parallel","null","gate")})
