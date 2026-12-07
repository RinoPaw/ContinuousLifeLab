"""D13: explore to alter resource access, learn temporal credit."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time
T=4800;SEEDS=range(442,454);HAZ=(.025,.12);REGEN=(.035,.065)
ARMS=("never","random15","heuristic","immediate","td0","trace")
BASAL=.011;PRICE=.012;OPEN=16;HI=.052;LO=.012
COLS="alive energy action intake prospect_cost spill ledger_error stock0 stock1 timer0 timer1 quality0 quality1 cue0 cue1 obs0 obs1 fresh0 fresh1 open_harvest explore td_error".split()
def rng(s,k):return np.random.default_rng(np.random.SeedSequence([s,k]))
def world(s,h):
    r=rng(s,1);q=np.empty((T,2),bool);q[0]=r.random(2)<.5;flip=r.random((T,2))<h
    for t in range(1,T):q[t]=q[t-1]^flip[t]
    cue=q^(r.random((T,2))>.65)
    return q,cue
def features(cue,obs,fresh,timer,E):
    f=np.zeros((4,24))
    for a in range(4):
        i=a%2;j=1-i;k=a//2*12
        f[a,k:k+12]=[1.,float(cue[i]),float(cue[j]),obs[i],obs[j],timer[i]/OPEN,timer[j]/OPEN,fresh[i],fresh[j],E/2,obs[i]*timer[i]/OPEN,float(cue[i])*timer[i]/OPEN]
    return f/np.sqrt(12)
def run(s,h,regen,arm):
    quality,cues=world(s,h);r=rng(s,4);eps=r.random(T);choice=r.random(T);tie=r.random((T,4))
    R=np.ones(2);timer=np.zeros(2,int);obs=np.full(2,.4);fresh=np.zeros(2);E=1.6
    w=np.zeros(24);elig=np.zeros(24);prev=None;reward=0.;tr=np.zeros((T,len(COLS)));life=0
    learn=arm in ("immediate","td0","trace");gamma=0. if arm=="immediate" else .96;lam=.85 if arm=="trace" else 0.
    for t in range(T):
        if E<=0:break
        R+=regen*(1-R);obs=.94*obs+.06*.4;fresh*=.94;cue=cues[t]
        legal=np.array([True,True,timer[0]==0,timer[1]==0]);ids=np.flatnonzero(legal);f=features(cue,obs,fresh,timer,E);explore=False;delta=0.
        if learn:
            vals=f@w
            if eps[t]<.15:
                a=int(ids[min(int(choice[t]*len(ids)),len(ids)-1)]);explore=True
            else:
                v=np.where(legal,vals,-np.inf);best=np.flatnonzero(v==v.max());a=int(best[np.argmax(tie[t,best])])
            if prev is not None:
                delta=reward+gamma*vals[a]-w@prev;elig=gamma*lam*elig+prev;w=np.clip(w+.12*delta*elig,-8,8)
        else:
            estimate=.7*obs+.3*np.where(cue,.65,.35);hy=np.where(timer>0,HI,LO)*estimate
            a=int(np.argmax(hy));closed=np.flatnonzero(timer==0)
            if len(closed):
                j=int(closed[np.argmax(estimate[closed])])
                if arm=="random15" and eps[t]<.15:a=int(2+closed[min(int(choice[t]*len(closed)),len(closed)-1)])
                if arm=="heuristic" and E>.1 and HI*estimate[j]>1.4*hy[a]:a=2+j
        i=a%2;potential=R[i]*(1. if quality[t,i] else .25);intake=cost=0.;opened=False
        if a<2:
            opened=bool(timer[i]>0);intake=(HI if opened else LO)*potential;R[i]*=.90 if opened else .975
        else:
            assert timer[i]==0;cost=PRICE;timer[i]=OPEN+1
        obs[i]=potential;fresh[i]=1.;timer=np.maximum(timer-1,0)
        raw=E+intake-BASAL-cost;spill=max(0.,raw-2.);newE=min(2.,raw);err=abs(newE-E-intake+BASAL+cost+spill);E=newE
        reward=(intake-BASAL-cost)/.02;prev=f[a].copy()
        if learn and (E<=0 or t==T-1):
            d=reward-w@prev;elig=gamma*lam*elig+prev;w=np.clip(w+.12*d*elig,-8,8)
        tr[t]=[1,E,a,intake,cost,spill,err,*R,*timer,*quality[t],*cue,*obs,*fresh,opened,explore,delta];life=t+1
    q=tr[:life];m=dict(life=life,survive=bool(life==T and E>0),final_energy=float(E),net=float(q[:,3].sum()-BASAL*life-q[:,4].sum()),intake=float(q[:,3].sum()),prospects=int((q[:,2]>=2).sum()),prospect_rate=float(np.mean(q[:,2]>=2)),open_harvest_rate=float(q[:,19].mean()),mean_stock=float(q[:,7:9].mean()),late_prospect_rate=float(np.mean(q[-min(life,800):,2]>=2)),late_open_harvest=float(q[-min(life,800):,19].mean()))
    return dict(trace=tr,quality=quality,cues=cues,columns=np.array(COLS),weights=w),m
def job(s,h,reg,out):
    rows=[]
    for arm in ARMS:
        a,m=run(s,h,reg,arm);f=pathlib.Path(out)/f"{arm}_s{s}_h{h}_r{reg}.npz";np.savez_compressed(f,**a);rows.append(dict(seed=s,hazard=h,regen=reg,arm=arm,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),**m))
    return rows
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",required=True,type=pathlib.Path);a=p.parse_args();a.out.mkdir(exist_ok=True);assert not list(a.out.glob("*.npz"))
    root=pathlib.Path(__file__).resolve().parents[1];start=time.time();commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip();rows=[]
    with cf.ProcessPoolExecutor(max_workers=10) as ex:
        fs={ex.submit(job,s,h,r,str(a.out)):(s,h,r) for s in SEEDS for h in HAZ for r in REGEN}
        for f in cf.as_completed(fs):rows+=f.result();print(len(rows),"/288",fs[f],flush=True)
    out={}
    for h in HAZ:
        out[str(h)]={}
        for r in REGEN:
            out[str(h)][str(r)]={}
            for arm in ARMS:
                q=[x for x in rows if x["hazard"]==h and x["regen"]==r and x["arm"]==arm];assert len(q)==12
                out[str(h)][str(r)][arm]={k:float(np.mean([x[k] for x in q])) for k in q[0] if k not in ("seed","hazard","regen","arm","sha256")}
    result=dict(commit=commit,seconds=time.time()-start,rows=rows,arms=out);(a.out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False));print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2),flush=True)
if __name__=="__main__":main()
