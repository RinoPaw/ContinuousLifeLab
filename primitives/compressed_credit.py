"""Online credit compression: UORO and separate Kronecker blocks.
Same stream, model, optimizer and update cadence across modes.
Fixed-weight gradient diagnostic; no hidden labels in training.
"""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import argparse,json,time
from pathlib import Path
import numpy as np
from online_credit import N,A,P,init,data,step,direct,sensitivity,probe,rng

MODES=("local","rtrl","uoro1","uoro8","kf1","kf4")
def compress(a,b,c,d,r):
    # Average independent rank-one estimates, with balanced factor magnitudes.
    # a,b represent propagated old term; c,d the new contribution.
    an=np.linalg.norm(a.reshape(len(a),-1),axis=1)
    bn=np.linalg.norm(b.reshape(len(b),-1),axis=1)
    cn=np.linalg.norm(c.reshape(len(c),-1),axis=1)
    dn=np.linalg.norm(d.reshape(len(d),-1),axis=1)
    x=np.sqrt((bn+1e-12)/(an+1e-12))
    y=np.sqrt((dn+1e-12)/(cn+1e-12))
    sign=r.choice(np.array([-1.,1.],dtype=a.dtype),len(a))
    def shape(s,v):return s.reshape((len(s),)+(1,)*(v.ndim-1))
    return (shape(x,a)*a+shape(sign*y,c)*c,shape(1/x,b)*b+shape(sign/y,d)*d)

class Credit:
    def __init__(self,mode,r,dtype=np.float32):
        self.mode=mode;self.r=r
        self.rank=int(mode[4:] if mode.startswith("uoro") else mode[2:]) if mode.startswith(("uoro","kf")) else 0
        k=self.rank
        self.state=[]
        if mode=="rtrl":self.state=[np.zeros((N,P),dtype)]
        elif mode.startswith("uoro"):self.state=[np.zeros((k,N),dtype),np.zeros((k,P),dtype)]
        elif mode.startswith("kf"):self.state=[np.zeros((k,N,N),dtype),np.zeros((k,N),dtype),np.zeros((k,N,N),dtype),np.zeros((k,A),dtype)]
        self.size=sum(x.size for x in self.state)
    def next(self,w,C,z,a,f,g,e,visible):
        W,U=w;d=C.T@e
        if self.mode=="local":return np.concatenate([v.ravel() for v in direct(w,f,g,a,d)])
        if self.mode=="rtrl":
            D=sensitivity(w,z,a,self.state[0]);grad=d@D
            self.state=[D-C.T@(C@D) if visible else D]
            return grad
        J=W*((1+U[a])*(1-f*f))[None,:]
        if self.mode.startswith("uoro"):
            u,v=self.state;k=self.rank
            nu=self.r.choice(np.array([-1.,1.],dtype=W.dtype),(k,N))
            v0=np.zeros_like(v)
            v0[:,:N*N]=(nu[:,:,None]*g[None,None,:]).reshape(k,-1)
            v0[:,N*N+a*N:N*N+(a+1)*N]=(nu@W)*f
            u,v=compress(u@J.T,v,nu,v0,self.r)
            grad=(u@d)@v/k
            if visible:u-= (u@C.T)@C
            self.state=[u,v]
            return grad
        # S_W[i,j,l] ~ M[i,j] v[l]; S_U[i,a,l] ~ L[i,l] q[a].
        # Direct terms are I x g and W diag(f) x one-hot(a), exactly.
        M,v,L,q=self.state;k=self.rank
        I=np.broadcast_to(np.eye(N,dtype=W.dtype),M.shape)
        gv=np.broadcast_to(g,v.shape)
        B=np.broadcast_to(W*f[None,:],L.shape)
        one=np.zeros_like(q);one[:,a]=1
        M,v=compress(J@M,v,I,gv,self.r)
        L,q=compress(J@L,q,B,one,self.r)
        dm=np.einsum("i,kij->kj",d,M);dl=np.einsum("i,kij->kj",d,L)
        grad=np.r_[np.einsum("ki,kj->ij",dm,v).ravel(),np.einsum("ka,ki->ai",q,dl).ravel()]/k
        if visible:
            M=M-C.T@(C@M);L=L-C.T@(C@L)
        self.state=[M,v,L,q]
        return grad
def diagnostic(seed,world,steps=512):
    w,C=init(seed);w=[v.astype("f") for v in w];C=C.astype("f")
    a,o,m=data(seed,world,steps);z=o[0]@C
    cs={mode:Credit(mode,rng(seed,700+i)) for i,mode in enumerate(MODES)}
    scores={mode:[] for mode in MODES};sum_g={mode:np.zeros(P) for mode in MODES}
    for t in range(steps):
        old=z;z,p,f,g,e=step(w,C,z,a[t],o[t+1],m[t+1])
        grads={mode:c.next(w,C,old,a[t],f,g,e,m[t+1]) for mode,c in cs.items()}
        if not m[t+1]:continue
        ref=grads["rtrl"];rn=np.linalg.norm(ref)
        for mode,grad in grads.items():
            gn=np.linalg.norm(grad)
            cos=float(grad@ref/(gn*rn+1e-12))
            scores[mode].append([cos,float(np.sum((grad-ref)**2)),float(rn**2)])
            sum_g[mode]+=grad
    out={}
    for mode in MODES:
        v=np.array(scores[mode]);g=sum_g[mode];ref=sum_g["rtrl"]
        out[mode]=dict(cos_mean=float(v[:,0].mean()),relative_rmse=float(np.sqrt(v[:,1].sum()/v[:,2].sum())),sum_cos=float(g@ref/(np.linalg.norm(g)*np.linalg.norm(ref)+1e-12)),scalars=cs[mode].size)
    return out
def run(seed,world,mode,steps,out):
    w,C=init(seed);w=[v.astype("f") for v in w];C=C.astype("f");a,o,m=data(seed,world,steps)
    z=o[0]@C;c=Credit(mode,rng(seed,701));mm=np.zeros(P,"f");vv=np.zeros(P,"f")
    num=0;start=time.perf_counter();checks={"0":probe(w,C,world,seed)};gnorm=[];failure=None
    for t in range(steps):
        old=z;z,p,f,g,e=step(w,C,z,a[t],o[t+1],m[t+1])
        grad=c.next(w,C,old,a[t],f,g,e,m[t+1])
        if not all(np.isfinite(v).all() for v in c.state) or not np.isfinite(grad).all():
            failure=t+1;break
        if m[t+1]:
            num+=1;norm=float(np.linalg.norm(grad));gnorm.append(norm)
            grad=grad/max(1.,norm);mm=.9*mm+.1*grad;vv=.999*vv+.001*grad*grad
            delta=.001*(mm/(1-.9**num))/(np.sqrt(vv/(1-.999**num))+1e-8)
            w[0]-=delta[:N*N].reshape(N,N);w[1]-=delta[N*N:].reshape(A,N)
        if t+1 in (2000,6000,12000,24000,48000,steps):checks[str(t+1)]=probe(w,C,world,seed)
    result=dict(seed=seed,world=world,mode=mode,steps=steps,completed=t+1,observed=num,trace_scalars=c.size,seconds=time.perf_counter()-start,gradient_norm_median=float(np.median(gnorm)) if gnorm else None,failure=failure,checkpoints=checks)
    out.mkdir(exist_ok=True,parents=True);key=f"{world}_{mode}_s{seed}"
    (out/(key+".json")).write_text(json.dumps(result,indent=2));np.savez_compressed(out/(key+".npz"),W=w[0],U=w[1],C=C)
    f=checks.get(str(steps),{});print(key,"state",failure,"roll8",round(f.get("roll8",-1),4),"gap12",round(f.get("acc_g12",-1),4),"s",round(result["seconds"],2),flush=True)
def selftest():
    w,C=init(0);z=np.linspace(-.2,.2,N);a=1;f=np.tanh(z);g=f*(1+w[1][a]);e=np.array([.4,-.3]);ref=np.concatenate([x.ravel() for x in direct(w,f,g,a,C.T@e)])
    # KF's direct term is an exact factorization, including action gates.
    for name in ("kf1","kf4","rtrl","local"):
        c=Credit(name,rng(0,999),np.float64);x=c.next(w,C,z,a,f,g,e,True)
        assert np.allclose(x,ref,atol=1e-8),name
    # UORO is unbiased in expectation, not sample-wise. Independent first-step estimates.
    c=Credit("uoro8",rng(0,999),np.float64);avg=np.zeros(P)
    for i in range(1024):
        for s in c.state:s.fill(0)
        avg+=c.next(w,C,z,a,f,g,e,True)/1024
    relative=np.linalg.norm(avg-ref)/np.linalg.norm(ref)
    assert relative<.12,relative
    print("PASS direct KF/RTRL gradients and UORO Monte Carlo",relative)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--seed",type=int,default=0);p.add_argument("--world",choices=["polarity","momentum"],default="polarity");p.add_argument("--mode",choices=MODES,default="kf1");p.add_argument("--steps",type=int,default=24000);p.add_argument("--out",default="compressed_validation");p.add_argument("--selftest",action="store_true");p.add_argument("--diagnostic",action="store_true");a=p.parse_args()
    if a.selftest:selftest()
    elif a.diagnostic:
        q=diagnostic(a.seed,a.world);out=Path(a.out);out.mkdir(parents=True,exist_ok=True);(out/f"gradient_{a.world}_s{a.seed}.json").write_text(json.dumps(q,indent=2));print(json.dumps(q))
    else:run(a.seed,a.world,a.mode,a.steps,Path(a.out))
