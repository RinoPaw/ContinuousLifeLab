"""Intrinsic drive comparison, not a reproduction of IAC or a life simulator.
Same context, predictive learner, external payoffs and exploration floor.
Oracle labels on unchosen sources are only used in frozen evaluation.
"""
import argparse,json
from pathlib import Path
import numpy as np
D=6;MODES=("random","reward","error1","error4","progress1","progress4")
def sigmoid(x):return 1/(1+np.exp(-np.clip(x,-30,30)))
def world(seed,difficulty,steps):
    r=np.random.default_rng(np.random.SeedSequence([seed,101]))
    w=r.normal(size=D);w/=np.linalg.norm(w)
    x=r.normal(size=(steps,D));x=np.column_stack((x,np.ones(steps)))
    clean=(x[:,:D]@w>0)
    y=np.column_stack((np.ones(steps),r.random(steps)<.5,clean^(r.random(steps)<difficulty))).astype(float)
    rr=np.random.default_rng(np.random.SeedSequence([seed,303]))
    z=rr.normal(size=(2048,D));z=np.column_stack((z,np.ones(len(z))))
    p=np.column_stack((np.ones(len(z)),np.full(len(z),.5),difficulty+(1-2*difficulty)*(z[:,:D]@w>0)))
    return x,y,z,p
def run(seed,difficulty,mode,steps):
    x,y,z,p=world(seed,difficulty,steps)
    r=np.random.default_rng(np.random.SeedSequence([seed,202]))
    u=r.random((steps,2))
    W=np.zeros((3,D+1));q=np.zeros(3);hist=[[] for _ in range(3)]
    counts=np.zeros(3,int);choose=[];returns=[];check=[];scores=[]
    def test(t):
        pred=sigmoid(z@W.T)
        # Expected Brier error (includes irreducible Bernoulli variance).
        mse=np.mean((pred-p)**2+p*(1-p),axis=0)
        check.append(dict(t=t,brier=mse.tolist(),visits=counts.tolist()))
    test(0)
    for t in range(steps):
        error=np.array([np.mean(h[-32:]) if h else .25 for h in hist])
        progress=np.array([max(0.,np.mean(h[-32:-16])-np.mean(h[-16:])) if len(h)>=32 else 0. for h in hist])
        intrinsic=error if mode.startswith("error") else progress if mode.startswith("progress") else np.zeros(3)
        scale=float(mode[-1]) if mode[-1].isdigit() else 0.
        score=q+scale*intrinsic
        # Common 32 observations/channel warm start; included in all budgets.
        if t<96:a=t%3
        elif mode=="random" or u[t,0]<.05:a=min(2,int(u[t,1]*3))
        else:
            prob=np.exp((score-score.max())/.12);prob/=prob.sum()
            a=min(2,int(np.searchsorted(np.cumsum(prob),u[t,1])))
        pred=float(sigmoid(W[a]@x[t]));label=y[t,a]
        guess=pred>=.5
        # Payoff is a consequence of action and outcome, never a function of
        # probe accuracy. Safety reward is constant, noisy TV gives no reward.
        gain=.15 if a==0 else 0. if a==1 or t<1000 else (1. if guess==label else -1.)
        gain-=.03
        loss=(pred-label)**2
        hist[a].append(loss);W[a]+=.15*(label-pred)*x[t]
        q[a]+=.04*(gain-q[a]);counts[a]+=1
        choose.append(a);returns.append(gain);scores.append([float(q[a]),float(intrinsic[a]),float(score[a])])
        if (t+1)%200==0:test(t+1)
    if check[-1]["t"]!=steps:test(steps)
    a=np.array(choose);g=np.array(returns)
    return dict(seed=seed,difficulty=difficulty,mode=mode,steps=steps,pre_utility_share=(np.bincount(a[96:1000],minlength=3)/904).tolist(),pre_utility_brier=check[5]['brier'][2],visits=counts.tolist(),early_share=(np.bincount(a[96:400],minlength=3)/304).tolist(),late_share=(np.bincount(a[-400:],minlength=3)/400).tolist(),mean_reward=float(g.mean()),late_reward=float(g[-400:].mean()),cumulative_reward=float(g.sum()),checkpoints=check,learning_curve_mean=float(np.mean([v["brier"][2] for v in check])),mechanism_gain=.25-check[-1]["brier"][2],noise_gain=.25-check[-1]["brier"][1]),W,a,g,np.array(scores)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--seed",type=int,default=0);p.add_argument("--steps",type=int,default=2000);p.add_argument("--out",default="drive_delayed_validation");a=p.parse_args()
    out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    for difficulty in (0.,.2):
        for mode in MODES:
            res,W,actions,rewards,scores=run(a.seed,difficulty,mode,a.steps);key=f"noise{difficulty}_{mode}_s{a.seed}"
            (out/(key+".json")).write_text(json.dumps(res,indent=2))
            np.savez_compressed(out/(key+".npz"),W=W,actions=actions,rewards=rewards,scores=scores)
            print(key,"late share",np.round(res["late_share"],3),"reward",round(res["mean_reward"],3),"late",round(res["late_reward"],3),"model gain",round(res["mechanism_gain"],3),flush=True)
