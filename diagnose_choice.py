import numpy as np
from pathlib import Path
from dataclasses import replace
import json,csv
from experiment import C, Env, Agent, streams
ROOT=Path("diagnostics")
ROOT.mkdir(exist_ok=True)
def dump(name,obj):
    (ROOT/name).write_text(json.dumps(obj,indent=2),encoding="utf-8")
def bp_compare():
    results=[]
    for seed in range(3):
        cs=[C(steps=2000,switch=800,seed=seed,window=L) for L in (4,10)]
        agents=[Agent(c) for c in cs]; envs=[Env(c) for c in cs]
        maxdiff=0.; mismatches=0; maxstep=0.; scores=[[],[]]; clips=[[],[]]
        for t in range(2000):
            ps=[];acts=[]
            for i,(ag,e) in enumerate(zip(agents,envs)):
                forced=e.weak>0
                a,bar,ga,gr=ag.decide(e.x(),forced)
                ps.append(ag.pi(ag.h));acts.append(a)
                scores[i].append(float(np.sqrt(sum(np.sum(v*v) for v in gr.values()))))
                old=ag.p["R"].copy()
                r,*_=e.step(a);ag.update(bar,ga,gr,r,e.x())
                clips[i].append(float(np.linalg.norm(ag.p["R"]-old)))
            d=float(np.max(np.abs(ps[0]-ps[1])))
            if d>maxdiff:maxdiff=d;maxstep=t
            mismatches+=int(acts[0]!=acts[1])
        a,b=agents
        files=[np.load(Path("smoke")/f"bp_L{L}_eps0.1_s{seed}"/"weights.npz") for L in (4,10)]
        diff={k:float(np.linalg.norm(files[0][k]-files[1][k])) for k in a.p}
        rep=max(float(np.max(np.abs(ag.p[k]-f[k]))) for ag,f in zip(agents,files) for k in ag.p)
        results.append(dict(seed=seed,weight_diff=diff,max_policy_diff=maxdiff,max_diff_step=maxstep,action_mismatches=mismatches,mean_rec_score=[float(np.mean(v)) for v in scores],mean_R_update=[float(np.mean(v)) for v in clips],replay_max_error=rep,initial_R_spectral_radius=float(np.max(np.abs(np.linalg.eigvals(Agent(cs[0]).p["R"]))))))
    dump("bp_compare.json",results)
    print(json.dumps(results,indent=2))
def calibration():
    # Exact reference dynamics, same paired world streams, no learning.
    # Grid varies all effects; baseline is preserved.
    configs=[("original",.15,.02,.35,.015,.002)]
    for scale in (.25,.5,.75,1.):
        for tox in (.075,.095,.115,.135):
            configs.append((f"s{scale}_t{tox}",.15*scale,.02*scale,tox*scale,.015*scale,.002*scale))
    rows=[]
    for name,nut,safe,tox,decay,cost in configs:
        for policy in ("random","nutri","avoid_toxin"):
            for seed in range(5):
                c=C(steps=2000,switch=800,seed=seed);e=Env(c);rng=streams(seed)[2]
                H=.7;weak=0;dead=0;hs=[];loss=[];toxic=0;clipped=0;forced_count=0;due={}
                for t in range(c.steps):
                    eff=due.pop(t,0.)
                    if weak:
                        forced_count+=1;H=0.;reward=-.49;weak-=1
                        if eff:toxic+=1;clipped+=1
                        if not weak:H=.25
                    else:
                        ms=e.m[t]
                        if policy=="random":a=int(rng.random()*3)
                        else:
                            # choose according to physiology, not hidden pending toxin
                            target=0 if H<.7 else -1
                            candidates=np.flatnonzero(ms==target)
                            if len(candidates):a=int(candidates[0])
                            elif policy=="avoid_toxin" and H<.7 and np.any(ms==1):a=int(np.flatnonzero(ms==1)[0])
                            else:a=2
                        imm=0.
                        if a<2:
                            m=int(ms[a]);imm=(nut,safe,0.)[m]
                            if m==2:due[t+6]=due.get(t+6,0.)-tox
                        raw=H+imm+eff-decay-cost*(a<2)
                        if eff:toxic+=1;clipped+=int(raw<0)
                        H=max(0.,min(1.,raw));reward=-(H-.7)**2
                        if H==0:weak=10;dead+=1
                    hs.append(H);loss.append(-reward)
                rows.append(dict(config=name,nutri=nut,safe=safe,toxin=tox,decay=decay,cost=cost,policy=policy,seed=seed,mean_H=float(np.mean(hs)),loss=float(np.mean(loss)),exhaust=dead,forced_fraction=forced_count/2000,toxin_clipped_fraction=clipped/max(1,toxic)))
    with open(ROOT/"calibration_choice.csv","w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    summary=[]
    for name,*_ in configs:
        for p in ("random","nutri","avoid_toxin"):
            r=[x for x in rows if x["config"]==name and x["policy"]==p]
            summary.append(dict(config=name,policy=p,**{k:float(np.mean([x[k] for x in r])) for k in ("mean_H","loss","exhaust","forced_fraction","toxin_clipped_fraction")},max_exhaust=max(x["exhaust"] for x in r)))
    dump("calibration_choice_summary.json",summary)
    print("Original and qualifying random cases:")
    print(json.dumps([x for x in summary if x["config"]=="original" or (x["policy"]=="random" and x["max_exhaust"]<=15 and .35<=x["mean_H"]<=.65)],indent=2))
if __name__=="__main__":
    # skip repeated BP diagnostics
    calibration()
