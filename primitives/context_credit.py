"""Latent context inference from continuous random rule changes.
All learners have 224 trainable parameters; oracle alone receives rule for action remapping.
State-modulated action gate uses fixed cyclic feature pairing, no extra learned parameters.
"""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1";os.environ["OMP_NUM_THREADS"]="1"
import argparse,json,time
from pathlib import Path
import numpy as np
from online_credit import N,A,P,rng,correct
from factor_credit import config
from continual_rewire import trans
from develop_credit import rewire,remap
MODES=("base","mod","oracle","temporal")
def stream(seed,world,steps,dwell):
    r=rng(seed,202);a=r.integers(A,size=steps);theta=r.uniform(-np.pi,np.pi);s=np.array([np.cos(theta),np.sin(theta)])
    h=r.choice([-1.,1.]) if world=="polarity" else r.uniform(-.3,.3)
    rc=rng(seed,203);rule=np.zeros(steps,int)
    if dwell:
        rule=np.cumsum(rc.random(steps)<1/dwell)%2
    else:rule=np.arange(steps)//24000%2
    y=[s.copy()]
    for aa,c in zip(a,rule):s,h=trans(s,h,aa,world,int(c));y.append(s.copy())
    y=np.array(y);o=y+r.normal(0,.03,y.shape);mask=np.ones(steps+1,bool);i=5
    while i<=steps:
        i+=int(r.integers(5,10));n=int(r.integers(1,5));mask[i:i+n]=False;i+=n
    return a,np.where(mask[:,None],o,0).astype("f"),mask,rule,y
def action(a,rule,world,mode):
    if mode!="oracle" or rule==0:return a
    return np.where(a<2,1-a,a) if world=="polarity" else 2-a
def features(z,u,mode):
    f=np.tanh(z)
    v=1+np.roll(f,1,axis=-1) if mode=="mod" else np.ones_like(f)
    return f,v,f*(1+u*v)
def pred(w,z,a,mode):
    W,U=w;f,v,g=features(z,U[a],mode);return g@W.T
class Trace:
    def __init__(self,mask,C):
        self.i,self.j=np.where(mask);self.E=len(self.i);self.P=self.E+A*N
        self.S=np.zeros((N,self.P),"f");self.Q=np.eye(N,dtype="f")-C.T@C
    def deriv(self,w,z,a,mode):
        W,U=w;f,v,g=features(z,U[a],mode);p=W@g
        J=W*((1+U[a]*v)*(1-f*f))[None,:]
        if mode=="mod":J+=np.roll(W*(f*U[a])[None,:],-1,axis=1)*(1-f*f)[None,:]
        D=J@self.S;D[self.i,np.arange(self.E)]+=g[self.j]
        D[:,self.E+a*N:self.E+(a+1)*N]+=W*(f*v)[None,:]
        return p,D
    def update(self,D,visible):self.S=self.Q@D if visible else D
def infer(w,C,z,a,s,visible,world,mode,rule):
    p=pred(w,z,action(a,rule,world,mode),mode)
    return correct(p,s,np.broadcast_to(visible,len(z)),C,"local"),p@C.T
def hist(w,C,world,seed,mode,rule,n=256):
    r=rng(seed,889);theta=r.uniform(-np.pi,np.pi,n);s=np.stack((np.cos(theta),np.sin(theta)),axis=1);h=r.choice([-1.,1.],n) if world=="polarity" else r.uniform(-.35,.35,n);z=s@C
    # Identifying evidence: repeated move/hold/flip in polarity, varied torque in momentum.
    for k in range(24):
        a=np.full(n,(2,0,2,1,2)[k%5]) if world=="polarity" else r.integers(A,size=n)
        s,h=trans(s,h,a,world,rule);z,_=infer(w,C,z,a,s,True,world,mode,rule)
    return s,h,z
def assess(w,C,world,seed,mode):
    out={};states=[];coords=[]
    for rule in (0,1):
        s,h,z=hist(w,C,world,seed,mode,rule)
        states.append(z.copy());coords.append(s.copy())
        r=rng(seed,890);n=len(s)
        if world=="polarity":
            for k in range(11):
                a=r.integers(0,2,n);s,h=trans(s,h,a,world,rule);z,_=infer(w,C,z,a,s,k%2==1 or k==10,world,mode,rule)
            a=np.full(n,2);p=pred(w,z,action(a,rule,world,mode),mode)@C.T
            v=(p*np.stack((-s[:,1],s[:,0]),-1)).sum(1);out[f"acc{rule}"]=float(np.mean(np.where(v>=0,1,-1)==h))
        for k in range(1,9):
            a=r.integers(A,size=n);s,h=trans(s,h,a,world,rule);z=pred(w,z,action(a,rule,world,mode),mode)
            if k in (1,4,8):out[f"roll{k}_{rule}"]=float(np.mean((z@C.T-s)**2))
    # Fit on first half of each rule's histories; test on held-out angles.
    z=np.concatenate(states);s=np.concatenate(coords);labels=np.repeat([-1.,1.],len(states[0]));n=len(states[0]);ix=np.r_[np.arange(n//2),np.arange(n,n+n//2)];test=np.setdiff1d(np.arange(2*n),ix)
    null=z-(z@C.T)@C
    for name,f in (("position",s),("linear",null),("bilinear",np.column_stack((null,null*s[:,0,None],null*s[:,1,None])))):
        f=np.column_stack((f,np.ones(len(f))));coef=np.linalg.solve(f[ix].T@f[ix]+.01*np.eye(f.shape[1]),f[ix].T@labels[ix])
        out["decode_"+name]=float(np.mean(np.where(f[test]@coef>=0,1,-1)==labels[test]))
    out["worst_roll8"]=max(out["roll8_0"],out["roll8_1"])
    if world=="polarity":out["min_acc"]=min(out["acc0"],out["acc1"])
    return out
def transient(w,C,world,seed,mode):
    result={}
    for start in (0,1):
        s0,h0,z0=hist(w,C,world,seed,mode,start)
        for switch in (False,True):
            s,h,z=s0.copy(),h0.copy(),z0.copy();rule=1-start if switch else start;r=rng(seed,891)
            ms=[];acc=[]
            for t in range(32):
                a=r.integers(A,size=len(s));old=s.copy();s,h=trans(s,h,a,world,rule)
                z,p=infer(w,C,z,a,s,True,world,mode,rule);ms.append(float(np.mean((p-s)**2)))
                if world=="polarity":
                    keep=a==2;v=(p*np.stack((-old[:,1],old[:,0]),-1)).sum(1);acc.append(float(np.mean(np.where(v[keep]>=0,1,-1)==h[keep])))
            result[f"{start}_{int(switch)}"]=dict(mse=ms,move_acc=acc)
    return result
def run(seed,world,mode,dwell,steps,out):
    w,C,mask=config(seed,"sparse_global");a,o,m,rules,y=stream(seed,world,steps,dwell);z=o[0]@C
    c=Trace(mask,C);mm=np.zeros(c.P,"f");vv=mm.copy();age=np.zeros(c.P,np.int32);Q=c.Q
    checks={};start=time.perf_counter();events=[];virtual=None;score=np.zeros((N,N),"d");rr=rng(seed,912);num=0
    out.mkdir(exist_ok=True,parents=True);key=f"{world}_{mode}_d{dwell}_s{seed}";failure=None
    def save(t):
        checks[str(t)]=assess(w,C,world,seed,mode)
        np.savez_compressed(out/(key+f"_t{t}.npz"),W=w[0],U=w[1],C=C,mask=mask)
    save(0)
    for t in range(1,steps+1):
        aa=int(action(a[t-1],int(rules[t-1]),world,mode));old=z
        p,D=c.deriv(w,z,aa,mode);e=C@p-o[t] if m[t] else np.zeros(2,"f")
        z=p-C.T@e if m[t] else p;grad=(C.T@e)@D;c.update(D,m[t])
        if mode=="temporal" and t>=3873 and t<=32000:
            if (t+127)%2000==0 and t+127>=4000:virtual=Trace(np.ones((N,N),bool),C);score.fill(0)
            if virtual is not None:
                _,d=virtual.deriv(w,old,aa,mode)
                if m[t]:score+=((C.T@e)@d)[:N*N].reshape(N,N)
                virtual.update(d,m[t])
        if not np.isfinite(grad).all() or not np.isfinite(z).all() or not np.isfinite(c.S).all():failure=t;break
        if m[t]:
            num+=1;grad/=max(1.,float(np.linalg.norm(grad.astype("d"))));mm=.9*mm+.1*grad;vv=.999*vv+.001*grad*grad;age+=1
            delta=.001*(mm/(1-np.power(.9,age)))/(np.sqrt(vv/(1-np.power(.999,age)))+1e-8)
            w[0][c.i,c.j]-=delta[:c.E];w[1]-=delta[c.E:].reshape(A,N)
        if mode=="temporal" and 4000<=t<=32000 and t%2000==0:
            drop,grow=rewire(w[0],mask,"temporal",score,rr)
            c,mm,vv,age=remap(c,mask,C,mm,vv,age)
            # Exact imported class has no deriv method: transfer remapped state.
            new=Trace(mask,C);new.S=c.S;c=new;virtual=None;events.append(dict(tick=t,drop=drop,grow=grow))
        if t in (12000,24000,48000,72000,steps):save(t)
    q=dict(seed=seed,world=world,mode=mode,dwell=dwell,steps=steps,completed=t,failure=failure,observed=num,params=c.P,rule_fraction=float(rules.mean()),switches=int(np.sum(rules[1:]!=rules[:-1])),seconds=time.perf_counter()-start,checkpoints=checks,events=events)
    if failure is None:q["transient"]=transient(w,C,world,seed,mode)
    (out/(key+".json")).write_text(json.dumps(q,indent=2,allow_nan=False));print(key,checks.get(str(steps)),flush=True)
def selftest():
    w,C,mask=config(0,"sparse_global");w=[x.astype("d") for x in w];C=C.astype("d");z=rng(0,99).normal(0,.1,N);a=1
    for mode in ("base","mod"):
        c=Trace(mask,C);c.S.fill(0);p,D=c.deriv(w,z,a,mode)
        for k in (0,10,127,128,170,223):
            v,ix=(w[0],(c.i[k],c.j[k])) if k<c.E else (w[1],np.unravel_index(k-c.E,w[1].shape));old=v[ix]
            v[ix]=old+1e-5;up=pred(w,z,a,mode);v[ix]=old-1e-5;dn=pred(w,z,a,mode);v[ix]=old
            assert np.allclose((up-dn)/2e-5,D[:,k],atol=1e-7)
        S=rng(0,100).normal(0,.01,c.S.shape);c.S=S.copy();_,D1=c.deriv(w,z,a,mode);c.S.fill(0);_,D0=c.deriv(w,z,a,mode)
        for k in (0,10,223):
            assert np.allclose((pred(w,z+1e-5*S[:,k],a,mode)-pred(w,z-1e-5*S[:,k],a,mode))/2e-5,D1[:,k]-D0[:,k],atol=1e-7)
    print("PASS direct and recurrent sensitivity finite differences")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--seed",type=int,default=0);p.add_argument("--world",choices=["polarity","momentum"],default="polarity");p.add_argument("--mode",choices=MODES,default="base");p.add_argument("--dwell",type=int,default=64);p.add_argument("--steps",type=int,default=96000);p.add_argument("--out",default="context_pilot");p.add_argument("--selftest",action="store_true");a=p.parse_args()
    selftest() if a.selftest else run(a.seed,a.world,a.mode,a.dwell,a.steps,Path(a.out))
