"""Factorial interface x density, wide sparse pilot and trace-norm intervention.
No topology changes while training. Same data, Adam, N32 initialization.
"""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1";os.environ["OMP_NUM_THREADS"]="1"
import argparse,json,time
from pathlib import Path
import numpy as np
from online_credit import init,data,step,probe,rng
from topology_credit import topology,Trace
A=3
CASES=("dense_global","dense_local","sparse_global","sparse_local","wide_local","clip_random","clip_modular")
def config(seed,case):
    if case=="wide_local":
        n=160;r=rng(seed,101);q,_=np.linalg.qr(r.normal(size=(n,n)));U=r.normal(0,.02,(A,n));mask=np.zeros((n,n),bool);r=rng(seed,901)
        for i in range(n):
            j=(i-1)%n;pool=np.setdiff1d(np.arange(n),[i,j]);mask[i,[i,j,*r.choice(pool,2,replace=False)]]=True
        W=q*mask;W*=.95/max(abs(np.linalg.eigvals(W)))
        C=np.zeros((2,n));c,_=np.linalg.qr(rng(seed,902).normal(size=(8,2)));C[:,:8]=c.T
    else:
        w,globalC=init(seed)
        if case.startswith("dense"):
            W,U=w;mask=np.ones_like(W,bool)
            _,localC,_=topology(seed,"random")
        else:
            (W,U),localC,mask=topology(seed,"modular" if case=="clip_modular" else "random")
        C=globalC if case.endswith("global") else localC
    return [W.astype("f"),U.astype("f")],C.astype("f"),mask
class Exact:
    def __init__(self,mask,C):
        self.n=len(mask);self.i,self.j=np.where(mask);self.E=len(self.i);self.P=self.E+A*self.n
        self.S=np.zeros((self.n,self.P),"f");self.Q=np.eye(self.n,dtype="f")-C.T@C
        self.cols=self.j.reshape(self.n,4) if self.n>32 else None
        self.rows=np.arange(self.n)
    def next(self,w,C,z,a,f,g,e,visible):
        W,U=w;n=self.n;J=W*((1+U[a])*(1-f*f))[None,:]
        if self.cols is None:D=J@self.S
        else:
            j=self.cols[:,0];D=self.S[j]*J[self.rows,j,None]
            for k in range(1,4):
                j=self.cols[:,k];D+=self.S[j]*J[self.rows,j,None]
        D[self.i,np.arange(self.E)]+=g[self.j];D[:,self.E+a*n:self.E+(a+1)*n]+=W*f[None,:]
        if self.cols is None:
            grad=(C.T@e)@D;self.S=self.Q@D if visible else D
        else:
            grad=(C[:,:8].T@e)@D[:8]
            if visible:D[:8]-=C[:,:8].T@(C[:,:8]@D[:8])
            self.S=D
        return grad
def run(seed,world,case,steps,out):
    w,C,mask=config(seed,case);n=len(mask);a,o,m=data(seed,world,steps);z=o[0]@C
    clip=case.startswith("clip");c=Trace(mask,C,"snap2") if clip else Exact(mask,C)
    mm=np.zeros(c.P,"f");vv=mm.copy();num=0;checks={"0":probe(w,C,world,seed)};start=time.perf_counter();failure=None;clipped=0;peak=0.
    for t in range(steps):
        old=z;z,p,f,g,e=step(w,C,z,a[t],o[t+1],m[t+1]);grad=c.next(w,C,old,a[t],f,g,e,m[t+1])
        if clip:
            norm=float(np.linalg.norm(c.S.astype("d")));peak=max(peak,norm)
            if norm>100.:c.S*=100./norm;clipped+=1
        if not np.isfinite(grad).all() or not np.isfinite(z).all() or not np.isfinite(c.S).all():failure=t+1;break
        if m[t+1]:
            num+=1;grad/=max(1.,float(np.linalg.norm(grad.astype("d"))));mm=.9*mm+.1*grad;vv=.999*vv+.001*grad*grad
            delta=.001*(mm/(1-.9**num))/(np.sqrt(vv/(1-.999**num))+1e-8)
            w[0][c.i,c.j]-=delta[:c.E];w[1]-=delta[c.E:].reshape(A,n)
        if t+1 in (2000,12000,24000,48000,steps):checks[str(t+1)]=probe(w,C,world,seed)
    q=dict(seed=seed,world=world,case=case,steps=steps,completed=t+1,observed=num,failure=failure,n=n,params=c.P,trace_scalars=c.S.size,clip_count=clipped,peak_preclip_norm=peak,seconds=time.perf_counter()-start,checkpoints=checks)
    out.mkdir(exist_ok=True,parents=True);key=f"{world}_{case}_s{seed}"
    (out/(key+".json")).write_text(json.dumps(q,indent=2));np.savez_compressed(out/(key+".npz"),W=w[0],U=w[1],C=C,mask=mask)
    f=checks.get(str(steps),{});print(key,"failure",failure,"acc12",round(f.get("acc_g12",-1),4),"roll8",round(f.get("roll8",-1),4),"clip",clipped,"sec",round(q["seconds"],2),flush=True)
def selftest():
    from online_credit import sensitivity
    for case in CASES[:4]:
        w,C,mask=config(0,case);c=Exact(mask,C);a,o,m=data(0,"polarity",12);z=o[0]@C;S=np.zeros((32,1120),"f");ix=np.r_[c.i*32+c.j,np.arange(1024,1120)]
        for t in range(12):
            old=z;z,p,f,g,e=step(w,C,z,a[t],o[t+1],m[t+1]);D=sensitivity(w,old,a[t],S)
            assert np.allclose(c.next(w,C,old,a[t],f,g,e,m[t+1]),((C.T@e)@D)[ix],atol=1e-6)
            S=D-C.T@(C@D) if m[t+1] else D
    w,C,mask=config(0,"wide_local");c=Exact(mask,C);assert c.P==1120
    rr=rng(0,1001);z=rr.normal(0,.1,len(mask)).astype("f");c.S[:]=rr.normal(0,.01,c.S.shape);S=c.S.copy();a=1;f=np.tanh(z);g=f*(1+w[1][a]);e=np.array([.4,-.2],"f")
    J=w[0]*((1+w[1][a])*(1-f*f))[None,:];D=J@S;D[c.i,np.arange(c.E)]+=g[c.j];D[:,c.E+a*c.n:c.E+(a+1)*c.n]+=w[0]*f[None,:]
    gr=c.next(w,C,z,a,f,g,e,True)
    assert np.allclose(gr,(C.T@e)@D,atol=1e-6) and np.allclose(c.S,c.Q@D,atol=1e-6)
    print("PASS exact sensitivity across interface, density and parameter-matched width")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--seed",type=int,default=0);p.add_argument("--world",choices=["polarity","momentum"],default="polarity");p.add_argument("--case",choices=CASES,default="dense_local");p.add_argument("--steps",type=int,default=48000);p.add_argument("--out",default="factor_validation");p.add_argument("--selftest",action="store_true");a=p.parse_args()
    selftest() if a.selftest else run(a.seed,a.world,a.case,a.steps,Path(a.out))
