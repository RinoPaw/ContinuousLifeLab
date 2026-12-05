"""Context-probe generalization: independent randomized action histories.
No fixed-prefix train/test leakage; compare initial and trained frozen checkpoints.
"""
import sys,json
from pathlib import Path
import numpy as np
from context_credit import rng,trans,infer,pred,action
from online_credit import A
def samples(w,C,world,mode,seed,tag,gap,n=512):
    r=rng(seed,tag);states=[];positions=[];labels=[];errs=[]
    for rule in (0,1):
        theta=r.uniform(-np.pi,np.pi,n);s=np.stack((np.cos(theta),np.sin(theta)),axis=1);h=r.choice([-1.,1.],n) if world=="polarity" else r.uniform(-.35,.35,n);z=s@C
        for t in range(32):
            a=r.integers(A,size=n);s,h=trans(s,h,a,world,rule);z,_=infer(w,C,z,a,s,t%4!=2,world,mode,rule)
        if world=="polarity":
            for t in range(gap):
                a=r.integers(0,2,n);s,h=trans(s,h,a,world,rule);z,_=infer(w,C,z,a,s,t%2==1 or t==gap-1,world,mode,rule)
        states.append(z-(z@C.T)@C);positions.append(s);labels.append(np.full(n,2*rule-1))
        aa=np.full(n,2);p=pred(w,z,action(aa,rule,world,mode),mode)@C.T;truth,hh=trans(s,h,aa,world,rule)
        if world=="polarity":
            v=(p*np.stack((-s[:,1],s[:,0]),-1)).sum(1);errs.append(float(np.mean(np.where(v>=0,1,-1)==hh)))
        else:errs.append(float(np.mean((p-truth)**2)))
    return np.concatenate(states),np.concatenate(positions),np.concatenate(labels),errs
def feats(z,s,name):
    x=s if name=="position" else z if name=="linear" else np.column_stack((z,z*s[:,0,None],z*s[:,1,None]))
    return np.column_stack((x,np.ones(len(x))))
folder=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(exist_ok=True)
rows=[]
for p in sorted(folder.glob("*.json")):
    q=json.loads(p.read_text())
    if q["failure"] is not None or q["completed"]!=q["steps"]:continue
    world,mode,seed=q["world"],q["mode"],q["seed"]
    for t in (0,q["steps"]):
        with np.load(p.with_name(p.stem+f"_t{t}.npz")) as f:w=[f["W"],f["U"]];C=f["C"]
        tr=samples(w,C,world,mode,seed,1101,0)
        for gap in ((0,11) if world=="polarity" else (0,)):
            te=samples(w,C,world,mode,seed,1102,gap);r=dict(world=world,mode=mode,dwell=q["dwell"],seed=seed,tick=t,gap=gap,rule_scores=te[3])
            for name in ("position","linear","bilinear"):
                x=feats(tr[0],tr[1],name);y=feats(te[0],te[1],name);coef=np.linalg.solve(x.T@x+.01*np.eye(x.shape[1]),x.T@tr[2]);r[name]=float(np.mean(np.where(y@coef>=0,1,-1)==te[2]))
            rows.append(r)
(out/"random_history.json").write_text(json.dumps(rows,indent=2,allow_nan=False))
for key in sorted({(r["world"],r["mode"],r["dwell"],r["tick"],r["gap"]) for r in rows}):
    rr=[r for r in rows if (r["world"],r["mode"],r["dwell"],r["tick"],r["gap"])==key]
    print(key,"n",len(rr),{k:round(float(np.mean([r[k] for r in rr])),4) for k in ("position","linear","bilinear")},"rule_scores",np.mean([r["rule_scores"] for r in rr],axis=0).round(4).tolist(),flush=True)
