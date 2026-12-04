"""Track A: masked sensory stream prediction, shared latent model.
Adaptation of Millidge et al. 2024 Eq 6/10/11 (unit precision, no controls).
No target in masked steps. Predict before correcting. Matched optimizer/batch
and settling count; BPTT differentiates through correction, local tPC does not.
"""
from pathlib import Path
import argparse,json,time
import numpy as np
N=32; B=8; T=64; LR=.003; ETA=.15
def init(seed,rho):
    r=np.random.default_rng(np.random.SeedSequence([seed,101]))
    q,_=np.linalg.qr(r.normal(size=(N,N)))
    return [q*rho,r.normal(0,.15,N)]
def stream(r,periods,T,B,kind="train"):
    period=r.choice(periods,size=B)
    phase=r.uniform(-np.pi,np.pi,B)
    y=np.sin(2*np.pi*np.arange(T)[:,None]/period[None,:]+phase)
    mask=np.ones_like(y,dtype=bool)
    if kind=="train":
        for j in range(B):
            k=int(r.integers(8,16))
            while k<T:
                n=int(r.integers(4,17));mask[k:min(T,k+n),j]=False;k+=n+int(r.integers(8,17))
    else:mask[40:40+kind,:]=False
    return y,mask
def trajectory(w,y,mask,K,mode=None):
    A,C=w;T,B=y.shape;h=np.zeros((B,N));p=np.empty_like(y)
    gA=np.zeros_like(A);gC=np.zeros_like(C);tape=[]
    # Construct observed-only buffer. The update cannot read hidden samples.
    obs=np.where(mask,y,0.);m=mask.astype(float)
    denom=max(1,m.sum())
    for t in range(T):
        hp=np.tanh(h);prior=hp@A.T
        fp=np.tanh(prior);p[t]=fp@C
        z=prior.copy();inner=[]
        for k in range(K):
            f=np.tanh(z);d=1-f*f;err=(obs[t]-f@C)*m[t]
            if mode=="bptt":inner.append((f,d,err))
            z=z+ETA*(prior-z+err[:,None]*C*d)
        if mode=="local":
            f=np.tanh(z);err=(obs[t]-f@C)*m[t]
            gA-=((z-prior)*m[t,:,None]).T@hp/denom
            gC-=err@f/denom
        if mode=="bptt":tape.append((hp,fp,inner))
        h=z
    if mode=="bptt":
        dh=np.zeros((B,N))
        for t in reversed(range(T)):
            hp,fp,inner=tape[t];dprior=np.zeros_like(dh)
            for f,d,err in reversed(inner):
                cd=C*d;s=(dh*cd).sum(1)
                gC+=ETA*((err[:,None]*dh*d).sum(0)-(m[t]*s)@f)
                dprior+=ETA*dh
                dh=(1-ETA)*dh+ETA*(-(m[t]*s)[:,None]*cd-2*err[:,None]*dh*C*f*d)
            e=(p[t]-obs[t])*m[t]/denom
            gC+=e@fp
            dprior+=dh+e[:,None]*C*(1-fp*fp)
            gA+=dprior.T@hp;dh=(dprior@A)*(1-hp*hp)
    return p,[gA,gC]
def eval_model(w,K,seed):
    r=np.random.default_rng(np.random.SeedSequence([seed,303]))
    out={}
    for period in (5,10,6,8,15,20):
        for gap in (8,24,64):
            y,m=stream(r,[period],40+gap+16,64,gap)
            p,_=trajectory(w,y,m,K)
            out[f"{period}_{gap}"]=dict(gap_mse=float(np.mean((p[~m]-y[~m])**2)),before_mse=float(np.mean((p[20:40]-y[20:40])**2)),recovery_mse=float(np.mean((p[40+gap]-y[40+gap])**2)),after_mse=float(np.mean((p[-8:]-y[-8:])**2)))
    return out
def run(seed,rho,mode,K,batches,out):
    w=init(seed,rho);initial=[a.copy() for a in w]
    mm=[np.zeros_like(a) for a in w];vv=[np.zeros_like(a) for a in w]
    r=np.random.default_rng(np.random.SeedSequence([seed,202]));nobs=0;start=time.perf_counter()
    for i in range(1,batches+1):
        y,m=stream(r,[5,10],T,B);nobs+=m.sum()
        p,g=trajectory(w,y,m,K,mode)
        norm=max(1.,np.sqrt(sum(np.sum(a*a) for a in g)))
        for j in range(2):
            a=g[j]/norm;mm[j]=.9*mm[j]+.1*a;vv[j]=.999*vv[j]+.001*a*a
            w[j]-=LR*(mm[j]/(1-.9**i))/(np.sqrt(vv[j]/(1-.999**i))+1e-8)
        assert all(np.isfinite(a).all() for a in w)
    final=eval_model(w,K,seed)
    res=dict(seed=seed,rho=rho,mode=mode,K=K,batches=batches,external_ticks=batches*T*B,settling_ticks=batches*T*B*K,observed_ticks=int(nobs),core_change=float(np.linalg.norm(w[0]-initial[0])),spectral_radius=float(max(abs(np.linalg.eigvals(w[0])))),seconds=time.perf_counter()-start,final=final)
    out.mkdir(parents=True,exist_ok=True);key=f"{mode}_K{K}_rho{rho}_s{seed}"
    (out/(key+".json")).write_text(json.dumps(res,indent=2));np.savez_compressed(out/(key+".npz"),A=w[0],C=w[1])
    print(key,"gap8/24/64",*[round(np.mean([final[f"{p}_{g}"]["gap_mse"] for p in (5,10)]),4) for g in (8,24,64)],"rho",round(res["spectral_radius"],3),"s",round(res["seconds"],2),flush=True)
def selftest():
    w=init(0,.5);r=np.random.default_rng(0);y,m=stream(r,[5,10],32,2)
    for K in (1,5):
        p,g=trajectory(w,y,m,K,"bptt")
        for j,a in enumerate(w):
            for idx in list(np.ndindex(a.shape))[:5]:
                old=a[idx];a[idx]=old+1e-6;u=trajectory(w,y,m,K)[0];a[idx]=old-1e-6;v=trajectory(w,y,m,K)[0];a[idx]=old
                n=(np.mean((u[m]-y[m])**2)-np.mean((v[m]-y[m])**2))/4e-6
                assert abs(n-g[j][idx])<1e-7,(K,j,idx,n,g[j][idx])
        changed=y.copy();changed[~m]=999
        for mode in ("local","bptt"):
            a,b=trajectory(w,y,m,K,mode);c,d=trajectory(w,changed,m,K,mode)
            assert np.array_equal(a,c) and all(np.array_equal(x,z) for x,z in zip(b,d))
    print("PASS gradient and hidden-sample isolation")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--seed",type=int,default=0);p.add_argument("--rho",type=float,default=.5);p.add_argument("--mode",default="local");p.add_argument("--K",type=int,default=1);p.add_argument("--batches",type=int,default=160);p.add_argument("--out",default="dyn_predict_pilot");p.add_argument("--selftest",action="store_true");a=p.parse_args()
    if a.selftest:selftest()
    else:run(a.seed,a.rho,a.mode,a.K,a.batches,Path(a.out))
