"""Paired retention, adaptation and savings; explicit censored threshold times.
Even-gap polarity scores are not primary because swapped hold/flip has parity symmetry.
"""
import json,csv
from pathlib import Path
import numpy as np
from continual_rewire import MODES,WARM,PHASE,TOTAL,INTERVAL,trans
from online_credit import N,rng,predict,correct
OUT=Path("continual_rewire_report");OUT.mkdir(exist_ok=True)
def odd_probe(w,C,seed,rule,gap=11):
    n=512;r=rng(seed,303);theta=r.uniform(-np.pi,np.pi,n//2);s=np.repeat(np.stack((np.cos(theta),np.sin(theta)),axis=-1),2,axis=0);h=np.tile([-1.,1.],n//2)
    prev,_=trans(s,-h,np.full(n,2),"polarity",rule);z=correct(predict(w,prev@C,np.full(n,2)),s,np.ones(n,bool),C,"local")
    for k in range(gap):
        a=np.repeat(r.integers(0,2,n//2),2);s,h=trans(s,h,a,"polarity",rule);z=correct(predict(w,z,a),s,np.full(n,k%2==1 or k==gap-1),C,"local")
    p=predict(w,z,np.full(n,2))@C.T;v=(p*np.stack((-s[:,1],s[:,0]),-1)).sum(1);return float(np.mean(np.where(v>=0,1,-1)==h))
def contextual_probe(w,C,seed,rule):
    n=512;r=rng(seed,889);theta=r.uniform(-np.pi,np.pi,n);s=np.stack((np.cos(theta),np.sin(theta)),axis=1);h=r.choice([-1.,1.],n)
    z=s@C
    # Three consecutive visible moves interleaved with hold and flip
    # identify both the polarity and the rule from action/position history.
    for a in (2,0,2,1,2):
        aa=np.full(n,a);s,h=trans(s,h,aa,"polarity",rule);z=correct(predict(w,z,aa),s,np.ones(n,bool),C,"local")
    for k in range(11):
        a=r.integers(0,2,n);s,h=trans(s,h,a,"polarity",rule);z=correct(predict(w,z,a),s,np.full(n,k%2==1 or k==10),C,"local")
    p=predict(w,z,np.full(n,2))@C.T;v=(p*np.stack((-s[:,1],s[:,0]),-1)).sum(1)
    acc=float(np.mean(np.where(v>=0,1,-1)==h))
    for k in range(8):
        a=r.integers(3,size=n);s,h=trans(s,h,a,"polarity",rule);z=predict(w,z,a)
    return acc,float(np.mean((z@C.T-s)**2))
def time_to(q,key,start,end,threshold):
    ticks=list(range(start,end+1,INTERVAL))
    # Sustained threshold at two consecutive checkpoints.
    for x,y in zip(ticks,ticks[1:]):
        if q[str(x)][key]["roll8"]<=threshold and q[str(y)][key]["roll8"]<=threshold:return x-start
    return None
rows=[];missing=[];failed=[]
for world in ("polarity","momentum"):
    for mode in MODES:
        for seed in range(3,8):
            path=Path("continual_rewire")/f"{world}_{mode}_s{seed}.json"
            if not path.exists():missing.append([world,mode,seed]);continue
            r=json.loads(path.read_text())
            if r["failure"] is not None or r["completed"]!=TOTAL:failed.append([world,mode,seed,r["failure"]]);continue
            q=r["checkpoints"];metric=lambda t,k:q[str(t)][k]["roll8"]
            ae=metric(WARM,"A");be=metric(WARM+PHASE,"B");old=metric(WARM+PHASE,"A");end=metric(TOTAL,"A")
            initial=time_to(q,"A",0,WARM,.25);adapt=time_to(q,"B",WARM,WARM+PHASE,.25);again=time_to(q,"A",WARM+PHASE,TOTAL,.25)
            target=ae*1.1;initial_own=time_to(q,"A",0,WARM,target);again_own=time_to(q,"A",WARM+PHASE,TOTAL,target)
            eligible=ae<=.25 and initial is not None
            log=r["events"];B=[x for x in log if x["tick"]<=WARM+PHASE];A2=[x for x in log if x["tick"]>WARM+PHASE]
            rr=dict(world=world,mode=mode,seed=seed,A_end=ae,B_start=metric(WARM,"B"),B_end=be,A_retained=old,A_recovery=end,B_retained=metric(TOTAL,"B"),forgetting=old-ae,
                initial_threshold=initial,adapt_threshold=adapt,relearn_threshold=again,eligible=eligible,savings=(1-again/initial) if eligible and initial and again is not None else None,
                initial_own=initial_own,relearn_own=again_own,own_savings=(1-again_own/initial_own) if eligible and initial_own and again_own is not None else None,
                overlap_B=B[-1]["overlap_A"] if B else 128,overlap_final=r["overlap_A"],events_B=len(B),events_A2=len(A2),
                unique_drops_B=len({j for x in B for j in x["drop"]}),unique_drops_A2=len({j for x in A2 for j in x["drop"]}))
            for phase,begin,end0 in (("B",WARM,WARM+PHASE),("A2",WARM+PHASE,TOTAL)):
                rr["online_"+phase]=float(np.mean([r["online_clean_mse"][str(t)] for t in range(begin+INTERVAL,end0+1,INTERVAL)]))
            if world=="polarity":
                with np.load(path.with_suffix(".npz")) as f:
                    w=[f["W"],f["U"]];C=f["C"]
                    rr["final_odd_A"]=odd_probe(w,C,seed,0);rr["final_odd_B"]=odd_probe(w,C,seed,1)
                    for rule,name in ((0,"A"),(1,"B")):
                        acc,mse=contextual_probe(w,C,seed,rule);rr["context_acc_"+name]=acc;rr["context_roll8_"+name]=mse
            rows.append(rr)
agg=[]
for world in ("polarity","momentum"):
    for mode in MODES:
        rr=[r for r in rows if r["world"]==world and r["mode"]==mode];eligible=[r for r in rr if r["eligible"]]
        if not rr:continue
        q=dict(world=world,mode=mode,n=len(rr),eligible=len(eligible))
        for k in ("A_end","B_start","B_end","A_retained","A_recovery","B_retained","forgetting","overlap_B","overlap_final","online_B","online_A2","unique_drops_B","unique_drops_A2","final_odd_A","final_odd_B","context_acc_A","context_acc_B","context_roll8_A","context_roll8_B"):
            if k in rr[0]:q[k]=float(np.mean([r[k] for r in rr]))
        for k in ("adapt_threshold","relearn_threshold","savings","relearn_own","own_savings"):
            src=rr if k=="adapt_threshold" else eligible;v=[r[k] for r in src if r[k] is not None]
            q[k+"_reached"]=len(v);q[k+"_total"]=len(src);q[k+"_median"]=float(np.median(v)) if v else None
        agg.append(q);print(json.dumps(q),flush=True)
(OUT/"summary.json").write_text(json.dumps(dict(groups=agg,rows=rows,missing=missing,failed=failed),indent=2,allow_nan=False))
for name,data in (("summary",agg),("paired",rows)):
    keys=list(dict.fromkeys(k for row in data for k in row))
    with (OUT/(name+".csv")).open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(data)
curves=[]
for world in ("polarity","momentum"):
    for mode in MODES:
        rr=[]
        for row in rows:
            if (row["world"],row["mode"])==(world,mode):
                path=Path("continual_rewire")/f"{world}_{mode}_s{row['seed']}.json"
                rr.append(json.loads(path.read_text()))
        if not rr:continue
        for t in range(0,TOTAL+1,INTERVAL):
            curves.append(dict(world=world,mode=mode,tick=t,n=len(rr),
                A=float(np.mean([r["checkpoints"][str(t)]["A"]["roll8"] for r in rr])),
                B=float(np.mean([r["checkpoints"][str(t)]["B"]["roll8"] for r in rr]))))
(OUT/"curves.json").write_text(json.dumps(curves,indent=2,allow_nan=False))
print("COMPLETED",len(rows),"MISSING",missing,"FAILED",failed,flush=True)
