"""Developmental rewiring: fixed degree, matched stream, magnitude pruning.
Four rules differ only in growth scoring. Exact active-parameter RTRL.
Temporal growth uses virtual absent-edge derivatives on a 128-tick window.
No hidden labels, reset of state, or replay. Not a biological locality claim.
"""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1";os.environ["OMP_NUM_THREADS"]="1"
import argparse,json,time
from pathlib import Path
import numpy as np
from online_credit import N,A,P,data,step,probe,rng,sensitivity,advance,predict,correct,histories
from factor_credit import config,Exact
MODES=("fixed","random","instant","temporal")
EVENTS=tuple(range(4000,32001,2000))
K=16;WINDOW=128

def frozen(w,C,mask,world,seed):
    r=rng(seed,303);n=512;out={}
    if world=="polarity":s,h,z=histories(w,C,"local",seed,12,n//2)
    else:
        t=r.uniform(-np.pi,np.pi,n);s=np.stack((np.cos(t),np.sin(t)),-1);h=r.uniform(-.35,.35,n);z=s@C
        for t in range(16):
            a=r.integers(A,size=n);s,h=advance(s,h,a,world)
            z=correct(predict(w,z,a),s,np.full(n,t%4!=2),C,"local")
    q=z-(z@C.T)@C;power=np.mean(q*q,axis=0);total=np.mean(z*z,axis=0)
    out["null_energy_fraction"]=float(power.sum()/max(total.sum(),1e-12))
    out["null_unit_energy"]=power.tolist();out["in_degree"]=mask.sum(1).tolist();out["out_degree"]=mask.sum(0).tolist()
    out["out_degree_sd"]=float(mask.sum(0).std())
    def cv(x):return float(np.std(x)/max(np.mean(x),1e-12))
    out["null_energy_cv"]=cv(power)
    # Apply same single-coordinate perturbation projected into decoder null space.
    # This preserves observed coordinates but is not an on-manifold intervention.
    a=np.full(n,2 if world=="polarity" else 1);truth,_=advance(s,h,a,world)
    base=float(np.mean((predict(w,z,a)@C.T-truth)**2));les=[]
    Q=np.eye(N)-C.T@C
    for i in range(N):
        zz=z-q[:,i,None]*Q[i][None,:]
        les.append(float(np.mean((predict(w,zz,a)@C.T-truth)**2))-base)
    out["lesion_delta"]=les;out["lesion_abs_cv"]=cv(np.abs(les))
    out["lesion_base_mse"]=base
    # Match original momentum probe RNG and rollout; exact radial/angular decomposition.
    if world=="momentum":
        a=r.integers(A,size=n) # one-step auxiliary probe consumes no random action in original
        # restore RNG by recreating the exact conditioning sequence
        r=rng(seed,303);r.uniform(-np.pi,np.pi,n);r.uniform(-.35,.35,n)
        for _ in range(16):r.integers(A,size=n)
        p=z.copy();y=s.copy();hh=h.copy()
        for t in range(1,9):
            a=r.integers(A,size=n);p=predict(w,p,a);y,hh=advance(y,hh,a,world)
            v=p@C.T;radius=np.linalg.norm(v,axis=1)
            cos=np.clip(np.sum(v*y,axis=1)/np.maximum(radius,1e-12),-1,1)
            radial=float(np.mean((radius-1)**2)/2)
            angular=float(np.mean(radius*(1-cos)))
            mse=float(np.mean((v-y)**2))
            assert abs(radial+angular-mse)<1e-6
            out["h"+str(t)]=dict(mse=mse,radial=radial,weighted_angular=angular,unit_radius_angular=float(np.mean(1-cos)),mean_radius=float(radius.mean()))
    return out

def rewire(W,mask,mode,score,r):
    # At most one drop per selected row; maintain exact in-degree four.
    old=mask.copy();weak=np.argmin(np.where(mask,np.abs(W),np.inf),axis=1)
    rows=np.argsort(np.abs(W[np.arange(N),weak]),kind="stable")[:K]
    drop=[];grow=[]
    for i in rows:
        j=weak[i];cand=np.flatnonzero(~old[i])
        k=int(r.choice(cand)) if mode=="random" else int(cand[np.argmax(np.abs(score[i,cand]))])
        drop.append(int(i*N+j));grow.append(int(i*N+k))
        mask[i,j]=False;mask[i,k]=True;W[i,j]=0.;W[i,k]=0.
    assert np.all(mask.sum(1)==4) and mask.sum()==128
    assert np.all(W[~mask]==0) and len(set(drop)&set(grow))==0
    return drop,grow

def remap(c,mask,C,mm,vv,age):
    new=Exact(mask,C);old_ids=np.r_[c.i*N+c.j,np.arange(N*N,P)]
    new_ids=np.r_[new.i*N+new.j,np.arange(N*N,P)]
    _,oi,ni=np.intersect1d(old_ids,new_ids,return_indices=True)
    new.S[:,ni]=c.S[:,oi]
    m=np.zeros(new.P,"f");v=m.copy();a=np.zeros(new.P,np.int32)
    m[ni]=mm[oi];v[ni]=vv[oi];a[ni]=age[oi]
    return new,m,v,a

def run(seed,world,mode,steps,out):
    w,C,mask=config(seed,"sparse_global");original=mask.copy();a,o,m=data(seed,world,steps);z=o[0]@C
    c=Exact(mask,C);mm=np.zeros(c.P,"f");vv=mm.copy();age=np.zeros(c.P,np.int32);num=0
    checks={"0":probe(w,C,world,seed)};before=frozen(w,C,mask,world,seed);r=rng(seed,912)
    eventlog=[];Svirtual=None;score=np.zeros((N,N),"d");count=0;start=time.perf_counter();failure=None
    events=[t for t in EVENTS if t<=steps]
    starts={t-WINDOW+1 for t in events}
    for t in range(steps):
        tick=t+1;old=z;z,p,f,g,e=step(w,C,z,a[t],o[t+1],m[t+1])
        grad=c.next(w,C,old,a[t],f,g,e,m[t+1])
        if mode!="fixed" and tick in starts:
            score.fill(0);count=0
            if mode=="temporal":Svirtual=np.zeros((N,P),"f")
        if mode=="temporal" and Svirtual is not None:
            D=sensitivity(w,old,a[t],Svirtual)
            if m[t+1]:
                score+=((C.T@e)@D)[:N*N].reshape(N,N);count+=1
            Svirtual=D-C.T@(C@D) if m[t+1] else D
        elif mode=="instant" and any(x-WINDOW<tick<=x for x in events) and m[t+1]:
            score+=np.outer(C.T@e,g);count+=1
        if not np.isfinite(grad).all() or not np.isfinite(z).all() or not np.isfinite(c.S).all():
            failure=tick;break
        if m[t+1]:
            num+=1;grad/=max(1.,float(np.linalg.norm(grad.astype("d"))));mm=.9*mm+.1*grad;vv=.999*vv+.001*grad*grad;age+=1
            delta=.001*(mm/(1-np.power(.9,age)))/(np.sqrt(vv/(1-np.power(.999,age)))+1e-8)
            w[0][c.i,c.j]-=delta[:c.E];w[1]-=delta[c.E:].reshape(A,N)
        if mode!="fixed" and tick in events:
            drop,grow=rewire(w[0],mask,mode,score,r)
            c,mm,vv,age=remap(c,mask,C,mm,vv,age)
            eventlog.append(dict(tick=tick,drop=drop,grow=grow,score_samples=count,overlap_initial=int((mask&original).sum())))
            Svirtual=None
        if tick in (2000,12000,24000,32000,48000,steps):checks[str(tick)]=probe(w,C,world,seed)
    q=dict(seed=seed,world=world,mode=mode,steps=steps,completed=tick,observed=num,failure=failure,params=c.P,seconds=time.perf_counter()-start,events=eventlog,checkpoints=checks,before=before)
    if failure is None:q["after"]=frozen(w,C,mask,world,seed)
    out.mkdir(exist_ok=True,parents=True);key=f"{world}_{mode}_s{seed}";(out/(key+".json")).write_text(json.dumps(q,indent=2,allow_nan=False));np.savez_compressed(out/(key+".npz"),W=w[0],U=w[1],C=C,mask=mask)
    f=checks.get(str(steps),{});print(key,"failure",failure,"roll8",round(f.get("roll8",-1),5),"acc12",round(f.get("acc_g12",-1),5),"events",len(eventlog),"s",round(q["seconds"],2),flush=True)

def selftest():
    w,C,mask=config(0,"sparse_global");c=Exact(mask,C);c.S.fill(2);m=np.ones(c.P,"f");v=m.copy();age=np.ones(c.P,np.int32)
    old=mask.copy();drop,grow=rewire(w[0],mask,"temporal",np.arange(N*N).reshape(N,N),rng(0,912))
    cc,mm,vv,aa=remap(c,mask,C,m,v,age);new_ids=np.r_[cc.i*N+cc.j,np.arange(N*N,P)];fresh=np.isin(new_ids,grow)
    assert fresh.sum()==K and np.all(cc.S[:,fresh]==0) and np.all(mm[fresh]==0) and np.all(aa[fresh]==0)
    assert np.all(cc.S[:,~fresh]==2) and np.all(mm[~fresh]==1) and np.all(aa[~fresh]==1)
    assert len(drop)==K and (old&mask).sum()==128-K
    d=frozen(w,C,mask,"momentum",0);assert abs(d["h8"]["mse"]-probe(w,C,"momentum",0)["roll8"])<1e-6
    print("PASS edge budget, fresh trace/moment reset, preserved trace and radial decomposition")
def baseline(out):
    rows=[]
    for world in ("polarity","momentum"):
        for seed in range(3,8):
            w,C,mask=config(seed,"sparse_global");b=frozen(w,C,mask,world,seed)
            with np.load(Path("factor_validation")/f"{world}_sparse_global_s{seed}.npz") as d:q=frozen([d["W"],d["U"]],d["C"],d["mask"],world,seed)
            rows.append(dict(world=world,seed=seed,before=b,after=q))
    out.mkdir(exist_ok=True,parents=True);(out/"frozen_baseline.json").write_text(json.dumps(rows,indent=2,allow_nan=False))
    for world in ("polarity","momentum"):
        rr=[x for x in rows if x["world"]==world]
        for phase in ("before","after"):
            print(world,phase,{k:round(float(np.mean([x[phase][k] for x in rr])),5) for k in ("null_energy_fraction","null_energy_cv","out_degree_sd","lesion_abs_cv")})
            if world=="momentum":print("roll8",{k:round(float(np.mean([x[phase]["h8"][k] for x in rr])),5) for k in rr[0][phase]["h8"]})
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--seed",type=int,default=0);p.add_argument("--world",choices=["polarity","momentum"],default="polarity");p.add_argument("--mode",choices=MODES,default="fixed");p.add_argument("--steps",type=int,default=48000);p.add_argument("--out",default="rewire_validation");p.add_argument("--selftest",action="store_true");p.add_argument("--baseline",action="store_true");a=p.parse_args()
    if a.selftest:selftest()
    elif a.baseline:baseline(Path(a.out))
    else:run(a.seed,a.world,a.mode,a.steps,Path(a.out))
