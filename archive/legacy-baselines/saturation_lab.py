"""Intervention on action-score saturation, independent of original baseline files."""
import argparse,json,csv,time
from pathlib import Path
import numpy as np
from memory_lab import Brain,N,BASE,TARGET
from continual_lab import obs,probe,snapshot,write

class DiagnosticBrain(Brain):
    def __init__(self,seed,gain,variant):
        super().__init__(seed,"learned",gain,.03)
        self.variant=variant
    def choose_diag(self,rule):
        p=self.probs();mu=.95*p+.025
        a=int(self.rng.choice(2,p=mu))
        centered=-p.copy();centered[a]+=1
        multiplier=.95*p[a]/mu[a]
        # All variants sample the same mixed policy. Only the score changes.
        # unscaled deliberately ignores mixture derivative; heuristic, biased.
        # floor retains the exact direction, with minimum scaling .1.
        if rule=="exact":d=centered*multiplier
        elif rule=="unscaled":d=centered
        elif rule=="floor":d=centered*max(.1,multiplier)
        else:raise ValueError(rule)
        return a,d,p,multiplier
def run(seed,share,variant,root):
    b=DiagnosticBrain(seed,.9,variant)
    rng=np.random.default_rng(np.random.SeedSequence([seed,701]))
    choices=6000;split=3000
    cues=rng.integers(0,2,choices);lags=rng.choice([1,3,6],choices)
    uf=rng.random(choices);noise=rng.normal(0,.15,(choices,7,2))
    H=BASE;logs=[];probes=[];pre=None
    for i in range(choices):
        if i==split:
            pre=snapshot(b)
            probes.append(dict(choice=i,**probe(b,seed,0,n=96)))
            probes.append(dict(choice=i,**probe(b,seed,1,n=96)))
        fam=int(uf[i]>=(.5 if i<split else share));cue=int(cues[i]);lag=int(lags[i]);correct=cue^(fam*int(i>=split))
        b.traces.clear()
        for k in range(lag+1):
            H+=.4*(BASE-H);b.advance(obs(fam,cue if k==0 else None,k==lag,H,noise[i,k]))
        rule="exact" if variant=="exact" or (variant=="switch_unscaled" and i<split) else ("floor" if variant=="floor" else "unscaled")
        a,d,p,m=b.choose_diag(rule)
        H=float(np.clip(H+(.12 if a==correct else -.12),0,1));r=-(H-TARGET)**2
        adv=(r-b.base)/.05
        old=b.R.copy();b.learn(d,r)
        logs.append(dict(choice=i+1,fam=fam,cue=cue,lag=lag,action=a,correct=int(a==correct),p_correct=float(p[correct]),p_selected=float(p[a]),score_multiplier=float(m),score_norm=float(np.linalg.norm(d)),adv=adv,R_update=float(np.linalg.norm(b.R-old)),reward=r))
        if (i+1)%200==0 and i+1!=split:
            probes.append(dict(choice=i+1,**probe(b,seed,int(i+1>split),n=64)))
    assert all(np.isfinite(v).all() for v in (b.X,b.R,b.A,b.b,b.a))
    post=probe(b,seed,1,n=192)
    out=root/f"{variant}_A{share}_s{seed}";out.mkdir(parents=True,exist_ok=False)
    write(out/"steps.csv",logs);write(out/"probes.csv",probes)
    np.savez_compressed(out/"pre.npz",**pre);np.savez_compressed(out/"post.npz",**snapshot(b))
    first=[p for p in probes if p["choice"]==split][0]
    after=[r for r in logs if split<r["choice"]<=split+200 and r["fam"]==1 and r["correct"]]
    res=dict(seed=seed,share=share,variant=variant,pre={k:v for k,v in first.items() if k!="choice"},post=post,
        early_B_correct_count=len(after),early_B_correct_median_multiplier=float(np.median([r["score_multiplier"] for r in after])) if after else None,
        early_B_correct_median_score=float(np.median([r["score_norm"] for r in after])) if after else None,
        revision=next((p["choice"]-split for p in probes if p["choice"]>split and min(p[f"B{l}"] for l in (1,3,6))>=.9),None))
    (out/"summary.json").write_text(json.dumps(res,indent=2));print(json.dumps(res),flush=True)
def main():
    p=argparse.ArgumentParser();p.add_argument("--seed",type=int,default=0);p.add_argument("--shares",default=".05,.5");p.add_argument("--variants",default="exact,unscaled,switch_unscaled,floor");p.add_argument("--out",default="saturation_results");a=p.parse_args()
    for share in map(float,a.shares.split(",")):
        for variant in a.variants.split(","):run(a.seed,share,variant,Path(a.out))
if __name__=="__main__":main()
