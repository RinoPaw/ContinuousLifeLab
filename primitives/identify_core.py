"""System identification diagnostic, not new agent architecture.
Matched open-loop motor commands and sensor streams; no reward/drive/planning.
Original prior settling vs exact observation projection vs sensory clamp.
Clamp+Adam tests optimizer/step-size sensitivity (not equal FLOPs).
2-D per-action affine LMS reference is deliberately structurally informed.
"""
import argparse,json,itertools
from pathlib import Path
import numpy as np
from common_core_pilot import Brain,N,A,rng,circle,trans,rew
class Latent(Brain):
    def __init__(self,seed,mode,inference):
        super().__init__(seed,mode,"reward",1)
        self.inference=inference;self.m=[np.zeros_like(self.W),np.zeros_like(self.U)];self.v=[x.copy() for x in self.m];self.t=0
    def correct(self,prior,o):
        if o is None:return prior.copy()
        if self.inference=="settle":return super().correct(prior,o)
        if self.inference=="project":return prior+(o-prior@self.C.T)@self.C
        return o@self.C
    def update(self,a,o):
        old=self.z;prior=self.predict(old,a);z=self.correct(prior,o)
        if o is not None:
            d=z-prior;h=np.tanh(old);gU=np.zeros_like(self.U)
            if self.mode=="gate":
                gW=np.outer(d,h*(1+self.U[a]));gU[a]=(self.W.T@d)*h
            else:gW=np.outer(d,h);gU[a]=d
            if self.inference=="clamp_adam":
                self.t+=1
                for j,(w,g) in enumerate(((self.W,gW),(self.U,gU))):
                    self.m[j]=.9*self.m[j]+.1*g;self.v[j]=.999*self.v[j]+.001*g*g
                    w+=.003*(self.m[j]/(1-.9**self.t))/(np.sqrt(self.v[j]/(1-.999**self.t))+1e-8)
            else:
                self.W+=.035*gW;self.U+=.035*gU
            self.U=np.clip(self.U,-2,2);n=np.linalg.norm(self.W)
            if n>8:self.W*=8/n
        self.z=z
    def decode(self,z):return z@self.C.T
class Linear:
    def __init__(self,seed):
        self.W=np.zeros((A,3,2));self.z=np.zeros(2)
    def predict(self,z,a):
        f=np.concatenate((z,np.ones(z.shape[:-1]+(1,))),axis=-1)
        return np.einsum("...i,...ij->...j",f,self.W[a])
    def correct(self,prior,o):return prior.copy() if o is None else o.copy()
    def decode(self,z):return z
    def update(self,a,o):
        p=self.predict(self.z,a)
        if o is not None:
            f=np.r_[self.z,1.];self.W[a]+=.08*np.outer(f,o-p)/(.1+f@f)
        self.z=self.correct(p,o)
def train_stream(seed,steps):
    r=rng(seed,202);a=r.integers(0,A,steps);noise=circle(r.uniform(-np.pi,np.pi,steps));obsnoise=r.normal(0,.06,(steps,2))
    mask=np.ones(steps,bool);i=10
    while i<steps:
        i+=int(r.integers(5,12));n=int(r.integers(1,5));mask[i:i+n]=False;i+=n
    s=circle(r.uniform(-np.pi,np.pi));initial=s.copy();ys=[]
    for t in range(steps):s=trans(s,a[t],noise[t]);ys.append(s.copy())
    y=np.array(ys);return a,y,y+obsnoise,mask,initial
def probe(b,seed):
    r=rng(seed,404);B=512;s=circle(r.uniform(-np.pi,np.pi,B));z=np.zeros((B,b.z.size))
    for _ in range(8):
        a=r.choice([0,2,3],B);s=trans(s,a,s);z=b.correct(b.predict(z,a),s)
    est=b.decode(z)
    out={"state_mse":float(np.mean((est-s)**2))}
    true=s.copy();p=z.copy()
    for t in range(1,9):
        a=r.choice([0,2,3],B);true=trans(true,a,true);p=b.predict(p,a)
        if t in (1,2,4,8):out["mse"+str(t)]=float(np.mean((b.decode(p)-true)**2))
    # Planning probe: oracle reward and true return, no learnt reward head.
    # All planners have same starts and deterministic candidate sequences.
    seq=np.array(list(itertools.product([0,2,3],repeat=2)))
    scores=[];actual=[]
    for a,c in seq:
        p1=b.predict(z,a);p2=b.predict(p1,c)
        s1=trans(s,a,s);s2=trans(s1,c,s1)
        scores.append(rew(b.decode(p1),a,True)+.95*rew(b.decode(p2),c,True))
        actual.append(rew(s1,a,True)+.95*rew(s2,c,True))
    scores=np.array(scores);actual=np.array(actual);best=actual.max(0)
    choice=scores.argmax(0);out["plan_regret"]=float(np.mean(best-actual[choice,np.arange(B)]))
    out["random_regret"]=float(np.mean(best-actual.mean(0)))
    # Score action permutation destroys the transition-to-action association.
    out["shuffled_regret"]=float(np.mean(best-actual[(choice+3)%len(seq),np.arange(B)]))
    return out
def run(seed,mode,inference,visibility,steps,out):
    a,y,o,mask,s=train_stream(seed,steps)
    if visibility=="full":mask[:]=True
    b=Linear(seed) if mode=="linear" else Latent(seed,mode,inference)
    b.z=b.correct(b.z,s)
    checkpoints={"0":probe(b,seed)}
    for t in range(steps):
        b.update(int(a[t]),o[t] if mask[t] else None)
        if t+1 in (1000,2400,steps):checkpoints[str(t+1)]=probe(b,seed)
        assert np.isfinite(b.z).all()
    res=dict(seed=seed,mode=mode,inference=inference,visibility=visibility,steps=steps,observed=int(mask.sum()),counts=np.bincount(a,minlength=4).tolist(),checkpoints=checkpoints)
    out.mkdir(parents=True,exist_ok=True);key=f"{mode}_{inference}_{visibility}_s{seed}"
    (out/(key+".json")).write_text(json.dumps(res,indent=2))
    np.savez_compressed(out/(key+".npz"),**({"W":b.W} if mode=="linear" else {"W":b.W,"U":b.U,"C":b.C}))
    p=checkpoints[str(steps)];print(key,"state/1/2/4/8",*[round(p[k],4) for k in ("state_mse","mse1","mse2","mse4","mse8")],"regret",round(p["plan_regret"],4),flush=True)
def selftest():
    r=rng(0,999);o=r.normal(size=2)
    for mode in ("dense","gate"):
        for inf in ("settle","project","clamp","clamp_adam"):
            b=Latent(0,mode,inf);p=b.predict(b.z,2)
            assert np.array_equal(b.correct(p,None),p)
            if inf!="settle":assert np.allclose(b.decode(b.correct(p,o)),o)
            w=b.W.copy();u=b.U.copy();b.update(2,None)
            assert np.array_equal(w,b.W) and np.array_equal(u,b.U)
    print("PASS observation projection and missing-update tests")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--seed",type=int,default=0);p.add_argument("--steps",type=int,default=4000);p.add_argument("--out",default="identify_pilot");p.add_argument("--selftest",action="store_true");a=p.parse_args()
    if a.selftest:selftest()
    else:
        for v in ("full","masked"):
            for m in ("dense","gate"):
                for i in ("settle","project","clamp","clamp_adam"):
                    run(a.seed,m,i,v,a.steps,Path(a.out))
            run(a.seed,"linear","clamp",v,a.steps,Path(a.out))
