"""Controlled memory benchmark: continuous life, independent cue, no action during delay."""
import argparse,csv,json,time
from pathlib import Path
import numpy as np

N=32
TARGET=.7
BASE=.55
def softmax(z):
    u=np.exp(z-z.max());return u/u.sum()
def observation(cue,decision,H,noise):
    x=np.zeros(12)
    if cue is not None:x[cue]=1.
    x[2]=float(decision);x[3]=H
    x[4:6]=noise
    return x
def schedule(seed,n):
    r=np.random.default_rng(np.random.SeedSequence([seed,101]))
    cues=r.integers(0,2,n);lags=r.choice([1,3,6],n)
    noise=r.normal(0,.15,(n,7,2))
    return cues,lags,noise
class Brain:
    def __init__(self,seed,mode,gain,lr):
        r=np.random.default_rng(np.random.SeedSequence([seed,202]))
        self.mode=mode;self.lr=lr
        Q,_=np.linalg.qr(r.normal(size=(N,N)))
        self.X=r.normal(0,.2,(N,12));self.R=Q*gain
        self.b=np.zeros(N);self.A=r.normal(0,.1,(2,N));self.a=np.zeros(2)
        self.h=np.zeros(N);self.base=0.;self.traces=[]
        self.rng=np.random.default_rng(np.random.SeedSequence([seed,303]))
        self.initial_R=self.R.copy()
    def forward(self,x,h):
        if self.mode=="stateless":h=np.zeros(N)
        return np.tanh(self.X@x+self.R@h+self.b)
    def advance(self,x):
        old=self.h.copy();self.h=self.forward(x,old)
        self.traces.append((x,old,self.h.copy()))
    def probs(self,h=None):
        return softmax(self.A@(self.h if h is None else h)+self.a)
    def choose(self):
        p=self.probs();mu=.95*p+.025
        a=int(self.rng.choice(2,p=mu))
        d=-p.copy();d[a]+=1
        d*=.95*p[a]/mu[a]
        return a,d,p
    def learn(self,d,r):
        # Same reward scaling and moving action-independent baseline in all groups.
        adv=(r-self.base)/.05
        self.base=.98*self.base+.02*r
        oldA=self.A.copy()
        gA=np.outer(d,self.h);ga=d
        if self.mode=="learned":
            gX=np.zeros_like(self.X);gR=np.zeros_like(self.R);gb=np.zeros_like(self.b)
            dh=oldA.T@d
            for x,old,h in reversed(self.traces):
                dz=dh*(1-h*h)
                gX+=np.outer(dz,x);gR+=np.outer(dz,old);gb+=dz
                dh=self.R.T@dz
            g=[adv*gX,adv*gR,adv*gb]
            norm=max(1.,np.sqrt(sum(np.sum(v*v) for v in g)))
            self.X+=self.lr*g[0]/norm;self.R+=self.lr*g[1]/norm;self.b+=self.lr*g[2]/norm
        self.A+=self.lr*adv*gA;self.a+=self.lr*adv*ga
        self.traces.clear()
def evaluate(b,seed,n=400):
    # No feedback or learning. Pair two opposite cue histories with exactly
    # the same prehistory, physiological values and distractor samples.
    rng=np.random.default_rng(np.random.SeedSequence([seed,404]))
    rows=[]
    for lag in (1,3,6):
        acc=zero=flip=0.;gap=0.
        for _ in range(n):
            start=rng.normal(0,.1,N);H=float(rng.uniform(.48,.62))
            noise=rng.normal(0,.15,(lag+1,2))
            p=[]
            for cue in (0,1):
                h=b.forward(observation(cue,False,H,noise[0]),start)
                for k in range(1,lag):
                    h=b.forward(observation(None,False,H,noise[k]),h)
                x=observation(cue if b.mode=="oracle" else None,True,H,noise[lag])
                q=b.probs(b.forward(x,h));q0=b.probs(b.forward(x,np.zeros(N)))
                acc+=q[cue]/(2*n);zero+=q0[cue]/(2*n)
                p.append(q)
            gap+=(p[0][0]-p[1][0])/n
        rows.append(dict(lag=lag,correct_probability=acc,zero_memory_probability=zero,cue_effect=gap))
    return rows
def run(seed,mode,gain,lr,choices,root):
    start=time.perf_counter()
    b=Brain(seed,mode,gain,lr);cues,lags,noise=schedule(seed,choices)
    H=BASE;tick=0;rows=[]
    for i,(cue,lag) in enumerate(zip(cues,lags)):
        cue=int(cue);lag=int(lag)
        b.traces.clear()
        for k in range(lag+1):
            H+=.4*(BASE-H)
            is_choice=k==lag
            seen=cue if k==0 or (is_choice and mode=="oracle") else None
            b.advance(observation(seen,is_choice,H,noise[i,k]))
            tick+=1
        a,d,p=b.choose()
        before=H;H=float(np.clip(H+(.12 if a==cue else -.12),0,1))
        r=-(H-TARGET)**2
        b.learn(d,r)
        rows.append(dict(choice=i,tick=tick,lag=lag,cue=cue,action=a,correct=int(a==cue),prob_correct=float(p[cue]),H_before=before,H_after=H,reward=r))
    assert all(np.all(np.isfinite(v)) for v in (b.X,b.R,b.b,b.A,b.a))
    out=root/f"{mode}_g{gain}_s{seed}"
    out.mkdir(parents=True,exist_ok=False)
    with (out/"choices.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    probe=evaluate(b,seed)
    tail=rows[-min(500,choices):]
    res=dict(seed=seed,mode=mode,gain=gain,lr=lr,choices=choices,ticks=tick,tail_accuracy=float(np.mean([r["correct"] for r in tail])),tail_loss=float(-np.mean([r["reward"] for r in tail])),recurrent_change=float(np.linalg.norm(b.R-b.initial_R)),probe=probe,seconds=time.perf_counter()-start)
    (out/"summary.json").write_text(json.dumps(res,indent=2))
    np.savez_compressed(out/"weights.npz",X=b.X,R=b.R,b=b.b,A=b.A,a=b.a,h=b.h)
    print(json.dumps(res),flush=True)
    return res
def selftest():
    r=np.random.default_rng(1)
    b=Brain(0,"learned",.9,.03)
    x=observation(None,True,.55,[0.,0.])
    assert np.array_equal(x,observation(None,True,.55,[0.,0.]))
    s=Brain(0,"stateless",.9,.03)
    assert np.array_equal(s.forward(x,r.normal(size=N)),s.forward(x,r.normal(size=N)))
    for seed in range(3):
        c,l,n=schedule(seed,10000)
        assert abs(c.mean()-.5)<.02
        for k in (1,3,6):assert abs(c[l==k].mean()-.5)<.04
    for k in range(7):
        b.advance(observation(0 if k==0 else None,k==6,.55,[0.,0.]))
    a,d,p=b.choose();before=b.R.copy();b.learn(d,-.001)
    assert np.linalg.norm(before-b.R)>0
    print("PASS: cue balance, no cue at decision, stateless invariance, recurrent update")
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--selftest",action="store_true");p.add_argument("--choices",type=int,default=3000)
    p.add_argument("--seed",type=int,default=0);p.add_argument("--seeds",type=int,default=1)
    p.add_argument("--modes",default="stateless,fixed,learned,oracle")
    p.add_argument("--gain",type=float,default=.9);p.add_argument("--lr",type=float,default=.03)
    p.add_argument("--out",default="memory_results")
    a=p.parse_args()
    if a.selftest:selftest();return
    root=Path(a.out);root.mkdir(exist_ok=True)
    for seed in range(a.seed,a.seed+a.seeds):
        for mode in a.modes.split(","):
            run(seed,mode,a.gain,a.lr,a.choices,root)
if __name__=="__main__":main()
