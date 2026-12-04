"""Fixed topology x influence-support experiment.
N=32, four incoming W edges per unit (128), all 96 action gates.
SnAp-style prior influence masks include observation projection in reachability.
Dense numerical kernels intentionally used; reported support is theoretical storage.
"""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import argparse,json,time
from pathlib import Path
import numpy as np
from online_credit import N,A,init,data,step,probe,rng,advance,predict,correct,histories
MODES=("local","snap1","snap2","rtrl")
TOPOS=("random","modular")
def topology(seed,topo):
    r=rng(seed,901);w,C=init(seed)
    mask=np.zeros((N,N),bool)
    for i in range(N):
        if topo=="modular":
            start,end=(0,8) if i<8 else (8,N)
            j=start+(i-start-1)%(end-start)
            pool=np.setdiff1d(np.arange(start,end),[i,j])
            cols=[i,j,*r.choice(pool,2,replace=False)]
            if i in (0,4,8,16):cols[-1]=int(r.choice(np.arange(8,N) if i<8 else np.arange(8)))
        else:
            j=(i-1)%N;pool=np.setdiff1d(np.arange(N),[i,j]);cols=[i,j,*r.choice(pool,2,replace=False)]
        mask[i,cols]=True
    W=w[0]*mask;W*=.95/max(abs(np.linalg.eigvals(W)))
    # Same localized decoder in both topology groups, orthonormal rows.
    c,_=np.linalg.qr(rng(seed,902).normal(size=(8,2)))
    C=np.zeros((2,N));C[:,:8]=c.T
    return [W.astype("f"),w[1].astype("f")],C.astype("f"),mask
class Trace:
    def __init__(self,mask,C,mode,dtype=np.float32):
        self.mode=mode;self.i,self.j=np.where(mask);self.E=len(self.i);self.P=self.E+A*N
        self.Q=np.eye(N,dtype=dtype)-C.T@C
        # For support calculation, union of visible and missing observation transitions.
        Q=np.eye(N,dtype=bool);Q[:8,:8]=True
        self.B=np.zeros((N,self.P),bool);self.B[self.i,np.arange(self.E)]=True
        for a in range(A):self.B[:,self.E+a*N:self.E+(a+1)*N]=mask
        reach=self.B.copy()
        G=(mask.astype(int)@Q.astype(int))>0
        if mode=="snap2":reach|=(G.astype(int)@reach.astype(int))>0
        if mode=="rtrl":reach[:]=True
        self.reach=reach
        self.S=np.zeros((N,self.P),dtype) if mode!="local" else None
        self.support=int(reach.sum()) if self.S is not None else 0
        self.posterior_support=int(((Q.astype(int)@reach.astype(int))>0).sum()) if self.S is not None else 0
    def next(self,w,C,z,a,f,g,e,visible):
        W,U=w;d=C.T@e
        if self.mode=="local":
            gu=np.zeros_like(U);gu[a]=(W.T@d)*f
            return np.r_[d[self.i]*g[self.j],gu.ravel()]
        J=W*((1+U[a])*(1-f*f))[None,:]
        D=J@self.S
        D[self.i,np.arange(self.E)]+=g[self.j]
        D[:,self.E+a*N:self.E+(a+1)*N]+=W*f[None,:]
        D*=self.reach
        grad=d@D
        self.S=self.Q@D if visible else D
        return grad
def split_probe(w,C,world,seed):
    r=rng(seed,303);n=512
    if world=="polarity":
        s,h,z=histories(w,C,"local",seed,12,n//2)
    else:
        theta=r.uniform(-np.pi,np.pi,n);s=np.stack((np.cos(theta),np.sin(theta)),-1);h=r.uniform(-.35,.35,n);z=s@C
        for t in range(16):
            a=r.integers(A,size=n);s,h=advance(s,h,a,world);z=correct(predict(w,z,a),s,np.full(n,t%4!=2),C,"local")
    out={}
    # Use same bilinear features and held-out trials, per-unit count differs.
    for name,sl in (("io",slice(0,8)),("mem",slice(8,N))):
        zz=z[:,sl];f=np.column_stack((zz,zz*s[:,0,None],zz*s[:,1,None],np.ones(n)));k=n//2
        coef=np.linalg.solve(f[:k].T@f[:k]+.01*np.eye(f.shape[1]),f[:k].T@h[:k]);p=f[k:]@coef
        out[name+"_decode"]=float(np.mean(np.where(p>=0,1,-1)==h[k:])) if world=="polarity" else float(1-np.mean((p-h[k:])**2)/np.var(h[k:]))
    # One-time ablation of memory vs observation coordinates, same candidate actions.
    # IO erasure also removes known position; compare to same-size random ablation.
    a=np.full(n,2 if world=="polarity" else 1);truth,_=advance(s,h,a,world)
    for name,indices in (("intact",[]),("io",np.arange(8)),("mem",np.arange(8,N)),("mem8",r.choice(np.arange(8,N),8,replace=False))):
        zz=z.copy();zz[:,indices]=0 if len(indices) else zz[:,indices]
        pp=predict(w,zz,a)@C.T;out[name+"_lesion_mse"]=float(np.mean((pp-truth)**2))
    return out
def run(seed,world,topo,mode,steps,out):
    w,C,mask=topology(seed,topo);a,o,m=data(seed,world,steps);z=o[0]@C
    c=Trace(mask,C,mode);mm=np.zeros(c.P,"f");vv=mm.copy();num=0;checks={"0":probe(w,C,world,seed)};start=time.perf_counter();failure=None
    for t in range(steps):
        old=z;z,p,f,g,e=step(w,C,z,a[t],o[t+1],m[t+1]);grad=c.next(w,C,old,a[t],f,g,e,m[t+1])
        if not np.isfinite(grad).all() or not np.isfinite(z).all():failure=t+1;break
        if m[t+1]:
            num+=1;grad/=max(1.,np.linalg.norm(grad));mm=.9*mm+.1*grad;vv=.999*vv+.001*grad*grad
            delta=.001*(mm/(1-.9**num))/(np.sqrt(vv/(1-.999**num))+1e-8)
            w[0][c.i,c.j]-=delta[:c.E];w[1]-=delta[c.E:].reshape(A,N)
        if t+1 in (2000,12000,24000,48000,steps):checks[str(t+1)]=probe(w,C,world,seed)
    q=dict(seed=seed,world=world,topo=topo,mode=mode,steps=steps,completed=t+1,observed=num,failure=failure,params=c.P,prior_support=c.support,posterior_support=c.posterior_support,actual_trace_scalars=c.S.size if c.S is not None else 0,seconds=time.perf_counter()-start,checkpoints=checks)
    if failure is None:q["division"]=split_probe(w,C,world,seed)
    out.mkdir(exist_ok=True,parents=True);key=f"{world}_{topo}_{mode}_s{seed}"
    (out/(key+".json")).write_text(json.dumps(q,indent=2));np.savez_compressed(out/(key+".npz"),W=w[0],U=w[1],C=C,mask=mask)
    f=checks.get(str(steps),{});print(key,"failure",failure,"acc12",round(f.get("acc_g12",-1),4),"roll8",round(f.get("roll8",-1),4),"support",c.posterior_support,"sec",round(q["seconds"],2),flush=True)
def selftest():
    from online_credit import sensitivity
    for topo in TOPOS:
        w,C,mask=topology(0,topo);a,o,m=data(0,"polarity",32);z=o[0]@C;full=Trace(mask,C,"rtrl");s1=Trace(mask,C,"snap1");s2=Trace(mask,C,"snap2")
        S=np.zeros((N,N*N+A*N),"f");idx=np.r_[full.i*N+full.j,np.arange(N*N,N*N+A*N)]
        assert np.all(s1.reach<=s2.reach) and np.all(s2.reach<=full.reach)
        for t in range(len(a)):
            old=z;z,p,f,g,e=step(w,C,z,a[t],o[t+1],m[t+1]);D=sensitivity(w,old,a[t],S)
            gr=full.next(w,C,old,a[t],f,g,e,m[t+1]);assert np.allclose(gr,((C.T@e)@D)[idx],atol=1e-6)
            S=D-C.T@(C@D) if m[t+1] else D
        print(topo,"params",full.P,"support",s1.posterior_support,s2.posterior_support,full.posterior_support)
    print("PASS sparse parameter indexing, exact RTRL and nested support")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--seed",type=int,default=0);p.add_argument("--world",choices=["polarity","momentum"],default="polarity");p.add_argument("--topo",choices=TOPOS,default="modular");p.add_argument("--mode",choices=MODES,default="snap2");p.add_argument("--steps",type=int,default=12000);p.add_argument("--out",default="topology_pilot");p.add_argument("--selftest",action="store_true");a=p.parse_args()
    selftest() if a.selftest else run(a.seed,a.world,a.topo,a.mode,a.steps,Path(a.out))
