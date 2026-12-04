"""Known-dynamics Bayesian quadrature reference, not a learned model.
Independent trajectories, same histories and masks for every comparator.
Integrate initial angle and velocity posterior under deterministic dynamics.
Clean observations permit exact angular-velocity identification from first two positions.
"""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
from pathlib import Path
import numpy as np,json
from online_credit import rng,advance,predict,correct

def evaluate(seed,noise,na,nv,n=256):
    r=rng(seed,303);theta=r.uniform(-np.pi,np.pi,n);s=np.stack((np.cos(theta),np.sin(theta)),-1);h=r.uniform(-.35,.35,n)
    acts=r.integers(3,size=(24,n));ys=[s.copy()]
    for a in acts:s,h=advance(s,h,a,"momentum");ys.append(s.copy())
    ys=np.array(ys);o=ys+rng(seed,605).normal(0,noise,ys.shape);mask=np.array([True]+[t%4!=2 for t in range(16)])
    models={}
    for name,folder,key in [
        ("dense_rtrl","compressed_validation",f"momentum_rtrl_s{seed}"),
        ("dense_kf4","compressed_validation",f"momentum_kf4_s{seed}"),
        ("random_rtrl","topology_validation",f"momentum_random_rtrl_s{seed}"),
        ("modular_rtrl","topology_validation",f"momentum_modular_rtrl_s{seed}")]:
        path=Path(folder)/(key+".npz")
        if path.exists():
            with np.load(path) as d:models[name]=([d["W"],d["U"]],d["C"])
    out={}
    for name,(w,C) in models.items():
        z=o[0]@C
        for t in range(16):z=correct(predict(w,z,acts[t]),o[t+1],np.full(n,mask[t+1]),C,"local")
        for t in range(16,24):
            z=predict(w,z,acts[t])
            if t-15 in (1,4,8):out[f"{name}_roll{t-15}"]=float(np.mean((z@C.T-ys[t+1])**2))
    predictions=[]
    if noise==0:
        # First adjacent positions identify the post-action angular velocity.
        y0,y1=o[0],o[1]
        v=np.arctan2(y0[:,0]*y1[:,1]-y0[:,1]*y1[:,0],(y0*y1).sum(1))
        p=y1.copy()
        for t in range(1,24):
            p,v=advance(p,v,acts[t],"momentum")
            if t>=16:predictions.append(p.copy())
        ref="exact_observation_filter"
    else:
        # Uniform initial velocity prior; uniform circular angle prior.
        # Truncate angle offsets around first noisy observation to +/- .20 rad.
        # Posterior expected coordinates minimize squared prediction error.
        da=np.linspace(-.20,.20,na);vs=np.linspace(-.35,.35,nv)
        offsets=np.repeat(da,nv);vel=np.tile(vs,na)
        for t in range(8):predictions.append(np.empty((n,2)))
        for k in range(0,n,32):
            sl=slice(k,min(n,k+32));theta0=np.arctan2(o[0,sl,1],o[0,sl,0])
            ang=theta0[:,None]+offsets;v=np.broadcast_to(vel,ang.shape).copy()
            def ll(obs):
                return -( (np.cos(ang)-obs[:,0,None])**2+(np.sin(ang)-obs[:,1,None])**2 )/(2*noise**2)
            logw=ll(o[0,sl])
            for t in range(16):
                v=np.clip(.97*v+.065*(acts[t,sl,None]-1),-.42,.42);ang+=v
                if mask[t+1]:logw+=ll(o[t+1,sl])
            weights=np.exp(logw-logw.max(1,keepdims=True));weights/=weights.sum(1,keepdims=True)
            for t in range(16,24):
                v=np.clip(.97*v+.065*(acts[t,sl,None]-1),-.42,.42);ang+=v
                predictions[t-16][sl]=np.stack(((weights*np.cos(ang)).sum(1),(weights*np.sin(ang)).sum(1)),1)
        ref="bayes_grid"
    for h in (1,4,8):out[f"{ref}_roll{h}"]=float(np.mean((predictions[h-1]-ys[16+h])**2))
    return dict(seed=seed,noise=noise,na=na,nv=nv,n=n,**out)
if __name__=="__main__":
    rows=[]
    for s in range(3,8):
        for noise,na,nv in [(0.,1,1),(.03,15,71),(.03,31,141)]:
            q=evaluate(s,noise,na,nv);rows.append(q);print(q,flush=True)
    out=Path("topology_report");out.mkdir(exist_ok=True);(out/"momentum_filter.json").write_text(json.dumps(rows,indent=2))
    for noise,na,nv in [(0.,1,1),(.03,15,71),(.03,31,141)]:
        rr=[r for r in rows if (r["noise"],r["na"],r["nv"])==(noise,na,nv)]
        print("MEAN",noise,na,nv,{k:float(np.mean([r[k] for r in rr])) for k in rr[0] if "roll" in k})
