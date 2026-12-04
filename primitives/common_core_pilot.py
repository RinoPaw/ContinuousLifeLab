"""Minimal shared predictive core. Matched parameters, not matched plan FLOPs.
Four motor commands, two sensory dimensions, no regime signal or replay.
"""
import argparse,itertools,json,time
from pathlib import Path
import numpy as np
N=32;A=4;K=5
def rng(seed,tag):return np.random.default_rng(np.random.SeedSequence([seed,tag]))
def circle(t):return np.stack((np.cos(t),np.sin(t)),axis=-1)
def trans(s,a,n):
    a=np.asarray(a);s=np.asarray(s)
    z=np.where((a==1)[...,None],n,s)
    z=np.where((a==2)[...,None],np.stack((-s[...,1],s[...,0]),-1),z)
    return np.where((a==3)[...,None],np.stack((s[...,1],-s[...,0]),-1),z)
def rew(s,a,enable):
    return np.where(a==0,.15,np.where((a>=2)&enable&(s[...,0]>.65),1.25,0.))-.03
class Brain:
    def __init__(self,seed,mode,drive,H):
        r=rng(seed,101);q,_=np.linalg.qr(r.normal(size=(N,N)));self.W=.95*q
        self.U=r.normal(0,.02,(A,N));c,_=np.linalg.qr(r.normal(size=(N,2)));self.C=c.T
        self.R=np.zeros((A,2*N+1));self.F=np.zeros_like(self.R);self.S=np.zeros_like(self.R)
        self.F[:,-1]=self.S[:,-1]=.5
        self.z=np.zeros(N);self.mode=mode;self.drive=drive;self.H=H
        self.seq=np.array(list(itertools.product(range(A),repeat=H)));self.plan=0;self.settle=0
    def predict(self,z,a):
        f=np.tanh(z)
        if self.mode=="gate":return (f*(1+self.U[a]))@self.W.T
        return f@self.W.T+self.U[a]
    def features(self,z):
        f=np.tanh(z);return np.concatenate((f,f*f,np.ones(f.shape[:-1]+(1,))),axis=-1)
    def heads(self,z,a):
        f=self.features(z);r=(self.R[a]*f).sum(-1)
        fast=np.clip((self.F[a]*f).sum(-1),0,4);slow=np.clip((self.S[a]*f).sum(-1),0,4)
        b=fast if self.drive=="error" else np.maximum(0,slow-fast) if self.drive=="progress" else np.zeros_like(r)
        return np.clip(r,-.1,1.3),b
    def choose(self,u,v):
        z=np.broadcast_to(self.z,(len(self.seq),N));score=np.zeros(len(self.seq))
        for k in range(self.H):
            a=self.seq[:,k];r,b=self.heads(z,a);score+=.95**k*(r+2*b);z=self.predict(z,a)
        self.plan+=len(self.seq)*self.H
        score=score.reshape(A,-1).max(1);p=np.exp((score-score.max())/.12);p/=p.sum()
        return min(A-1,int(v*A)) if u<.08 else min(A-1,int(np.searchsorted(np.cumsum(p),v)))
    def correct(self,prior,o):
        if o is None:return prior.copy()
        z=prior.copy()
        for _ in range(K):z+=.2*(prior-z+(o-z@self.C.T)@self.C)
        return z
    def learn(self,a,o,r):
        old=self.z.copy();prior=self.predict(old,a);f=self.features(old);norm=.2+f@f
        self.R[a]+=.12*(r-self.R[a]@f)*f/norm
        z=self.correct(prior,o);d=z-prior
        if o is not None:
            self.settle+=K;err=float(np.mean((o-prior@self.C.T)**2))
            for h,lr in ((self.F,.18),(self.S,.018)):h[a]+=lr*(min(4.,err)-h[a]@f)*f/norm
            h=np.tanh(old)
            if self.mode=="gate":
                g=h*(1+self.U[a]);self.U[a]+=.035*(self.W.T@d)*h;self.W+=.035*np.outer(d,g)
            else:self.U[a]+=.035*d;self.W+=.035*np.outer(d,h)
            self.U=np.clip(self.U,-2,2);n=np.linalg.norm(self.W)
            if n>8:self.W*=8/n
        self.z=z
    def probe(self,seed):
        r=rng(seed,404);B=128;s=circle(r.uniform(-np.pi,np.pi,B));z=np.zeros((B,N))
        for _ in range(8):
            a=r.choice([0,2,3],B);s=trans(s,a,s);z=self.correct(self.predict(z,a),s)
        a=r.choice([2,3],B);s1=trans(s,a,s);p1=self.predict(z,a)
        a2=r.choice([2,3],B);s2=trans(s1,a2,s);p2=self.predict(p1,a2)
        return [float(np.mean((p1@self.C.T-s1)**2)),float(np.mean((p2@self.C.T-s2)**2))]
def run(seed,mode,drive,H,steps,switch,out):
    r=rng(seed,202);u=r.random((steps,2));noise=circle(r.uniform(-np.pi,np.pi,steps));obsnoise=r.normal(0,.06,(steps,2))
    mask=np.ones(steps,bool);i=10
    while i<steps:
        i+=int(r.integers(5,12));n=int(r.integers(1,5));mask[i:i+n]=False;i+=n
    s=circle(r.uniform(-np.pi,np.pi));b=Brain(seed,mode,drive,H);b.z=b.correct(b.z,s)
    actions=[];rewards=[];loss=[];probes=[];start=time.perf_counter()
    for t in range(steps):
        if t in (0,switch):probes.append([t,*b.probe(seed)])
        a=t%A if t<64 else b.choose(*u[t])
        s=trans(s,a,noise[t]);g=float(rew(s,a,t>=switch));o=s+obsnoise[t] if mask[t] else None
        p=b.predict(b.z,a)@b.C.T;loss.append(float(np.mean((p-s)**2)))
        b.learn(a,o,g);actions.append(a);rewards.append(g)
        assert np.isfinite(b.z).all()
    probes.append([steps,*b.probe(seed)]);a=np.array(actions);g=np.array(rewards);first=np.flatnonzero(g[switch:]>1)
    res=dict(seed=seed,mode=mode,drive=drive,H=H,steps=steps,switch=switch,pre_share=(np.bincount(a[64:switch],minlength=A)/(switch-64)).tolist(),post_share=(np.bincount(a[switch:],minlength=A)/(steps-switch)).tolist(),pre_reward=float(g[:switch].mean()),post_reward=float(g[switch:].mean()),mean_reward=float(g.mean()),first_high_reward=int(first[0]) if len(first) else None,high_reward_count=int((g>1).sum()),probes=probes,predloss_pre=float(np.mean(loss[64:switch])),predloss_post=float(np.mean(loss[switch:])),settle_ticks=b.settle,plan_ticks=b.plan,params=sum(v.size for v in (b.W,b.U,b.R,b.F,b.S)),fixed_C=b.C.size,seconds=time.perf_counter()-start)
    out.mkdir(parents=True,exist_ok=True);key=f"{mode}_{drive}_H{H}_s{seed}"
    (out/(key+".json")).write_text(json.dumps(res,indent=2));np.savez_compressed(out/(key+".npz"),W=b.W,U=b.U,C=b.C,R=b.R,F=b.F,S=b.S,actions=a,rewards=g,predloss=np.array(loss),mask=mask)
    print(key,"pre noise/mech",round(res["pre_share"][1],3),round(sum(res["pre_share"][2:]),3),"probe",np.round(probes[1][1:],3),"post",round(res["post_reward"],3),"first",res["first_high_reward"],"s",round(res["seconds"],2),flush=True)
def selftest():
    for mode in ("dense","gate"):
        b=Brain(0,mode,"progress",2);z=b.predict(b.z,2)
        assert np.array_equal(b.correct(z,None),z)
        W=b.W.copy();U=b.U.copy();b.learn(2,None,0.)
        assert np.array_equal(W,b.W) and np.array_equal(U,b.U)
    s=circle(np.linspace(-np.pi,np.pi,1000,endpoint=False))
    r1=np.stack([rew(trans(s,a,s),a,True) for a in (0,2,3)],1)
    r2=np.stack([rew(trans(s,a,s),a,True)+.95*rew(trans(trans(s,a,s),c,s),c,True) for a,c in itertools.product((0,2,3),repeat=2)],1)
    print("PASS masked update; oracle one/two return",r1.max(1).mean(),r2.max(1).mean())
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--seed",type=int,default=0);p.add_argument("--mode",default="gate");p.add_argument("--drive",default="progress");p.add_argument("--H",type=int,default=2);p.add_argument("--steps",type=int,default=2400);p.add_argument("--switch",type=int,default=1000);p.add_argument("--out",default="common_pilot");p.add_argument("--selftest",action="store_true");a=p.parse_args()
    if a.selftest:selftest()
    else:run(a.seed,a.mode,a.drive,a.H,a.steps,a.switch,Path(a.out))
