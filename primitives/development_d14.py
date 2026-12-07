"""D14: action chunk acquisition from successful trajectories."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time
T=4800;SEEDS=range(454,466);WORLDS=("stable","switch");REGEN=(.055,.085)
ARMS=("primitive","random_macro","mined_macro","oracle_macro")
BASAL=.011;PRICE=.004;OPEN=24;HI=.065;LO=.012
COLS="alive energy action intake cost spill ledger stock0 stock1 timer0 timer1 progress0 progress1 obs0 obs1 fresh0 fresh1 opened decision macro macro_step success explore".split()
def rng(s,k):return np.random.default_rng(np.random.SeedSequence([s,k]))
def world(s,w):
    r=rng(s,1);q=np.empty((T,2),bool);q[0]=r.random(2)<.5;flip=r.random((T,2))<.06
    for t in range(1,T):q[t]=q[t-1]^flip[t]
    cue=q^(r.random((T,2))>.65);g=rng(s,2);codes=np.array([g.permutation(3) for _ in range(2)]);other=codes.copy()
    for i in range(2):
        while np.array_equal(other[i],codes[i]):other[i]=g.permutation(3)
    return q,cue,codes,other if w=="switch" else codes.copy()
def features(cue,obs,fresh,timer,progress,E):
    f=np.zeros((10,80))
    for a in range(10):
        i=a%2;j=1-i;k=a//2*16
        f[a,k:k+16]=[1.,float(cue[i]),float(cue[j]),obs[i],obs[j],timer[i]/OPEN,timer[j]/OPEN,fresh[i],fresh[j],E/2,obs[i]*timer[i]/OPEN,float(progress[i]==0),float(progress[i]==1),float(progress[i]==2),progress[j]/2,float(cue[i])*obs[i]]
    return f/4
def run(s,w,regen,arm):
    quality,cues,code0,code1=world(s,w);r=rng(s,4);eps=r.random(T);choice=r.random(T);tie=r.random((T,10));mr=rng(s,5)
    R=np.ones(2);timer=np.zeros(2,int);progress=np.zeros(2,int);obs=np.full(2,.4);fresh=np.zeros(2);E=1.6
    weights=np.zeros(80);elig=np.zeros(80);prev=None;G=0.;duration=0;gamma=.96;lam=.85
    code=code0.copy();hist=[[],[]];known=[None,None];seen=[set(),set()];queue=[];macro_site=-1;macro_id=-1;macro_step=0;eventlog=[]
    tr=np.zeros((T,len(COLS)));life=0;macro_calls=0;macro_success=0;new_skills=0
    for t in range(T):
        if E<=0:break
        if t==2400 and w=="switch":code=code1.copy();progress[:]=0;hist=[[],[]]
        R+=regen*(1-R);obs=.94*obs+.06*.4;fresh*=.94;cue=cues[t];decision=not queue;explore=False
        if decision:
            legal=np.ones(10,bool)
            for a in range(2,8):legal[a]=timer[a%2]==0
            for i in range(2):legal[8+i]=timer[i]==0 and progress[i]==0 and (arm=="oracle_macro" or known[i] is not None)
            f=features(cue,obs,fresh,timer,progress,E);ids=np.flatnonzero(legal);vals=f@weights
            if eps[t]<.15:a=int(ids[min(int(choice[t]*len(ids)),len(ids)-1)]);explore=True
            else:
                v=np.where(legal,vals,-np.inf);best=np.flatnonzero(v==v.max());a=int(best[np.argmax(tie[t,best])])
            if prev is not None:
                delta=G+gamma**duration*vals[a]-weights@prev;elig=(gamma*lam)**duration*elig+prev;weights=np.clip(weights+.12*delta*elig,-8,8)
            prev=f[a].copy();G=0.;duration=0;macro_site=-1;macro_id=-1;macro_step=0
            if a>=8:
                i=a%2;seq=code[i].tolist() if arm=="oracle_macro" else list(known[i]);queue=[2+2*k+i for k in seq];macro_site=i;macro_calls+=1;macro_id=macro_calls
                eventlog.append(dict(t=t,event="call",site=i,seq=seq,id=macro_id))
        if queue:
            a=queue.pop(0);macro_step+=1
        i=a%2;potential=R[i]*(1. if quality[t,i] else .25);intake=cost=0.;opened=False;success=False
        if a<2:
            opened=bool(timer[i]>0);intake=(HI if opened else LO)*potential;R[i]*=.90 if opened else .975
        else:
            assert timer[i]==0;cost=PRICE;k=(a-2)//2;hist[i]=(hist[i]+[k])[-3:];seq=tuple(hist[i])
            if len(seq)==3 and seq==tuple(code[i]):
                success=True;timer[i]=OPEN+1;progress[i]=0;hist[i]=[]
                if macro_id>=0:macro_success+=1;queue=[]
                if seq not in seen[i] and arm in ("mined_macro","random_macro"):
                    seen[i].add(seq);known[i]=seq if arm=="mined_macro" else tuple(int(k) for k in mr.permutation(3));new_skills+=1
                    eventlog.append(dict(t=t,event="acquire",site=i,observed=list(seq),stored=list(known[i])))
            else:
                progress[i]=max([0]+[j for j in (1,2) if len(seq)>=j and seq[-j:]==tuple(code[i,:j])])
        obs[i]=potential;fresh[i]=1.;timer=np.maximum(timer-1,0)
        raw=E+intake-BASAL-cost;spill=max(0.,raw-2.);newE=min(2.,raw);err=abs(newE-E-intake+BASAL+cost+spill);E=newE
        G+=gamma**duration*(intake-BASAL-cost)/.02;duration+=1
        if E<=0 or t==T-1:
            delta=G-weights@prev;elig=(gamma*lam)**duration*elig+prev;weights=np.clip(weights+.12*delta*elig,-8,8)
        tr[t]=[1,E,a,intake,cost,spill,err,*R,*timer,*progress,*obs,*fresh,opened,decision,macro_id,macro_step,success,explore];life=t+1
    q=tr[:life];m=dict(life=life,survive=bool(life==T and E>0),final_energy=float(E),net=float(q[:,3].sum()-BASAL*life-q[:,4].sum()),intake=float(q[:,3].sum()),manip_rate=float(np.mean(q[:,2]>=2)),open_harvest_rate=float(q[:,17].mean()),openings=int(q[:,21].sum()),macro_calls=macro_calls,macro_success=macro_success,new_skills=new_skills,macro_fraction=float(np.mean(q[:,19]>0)),decisions=int(q[:,18].sum()),post_switch_openings=int(q[2400:,21].sum()))
    return dict(trace=tr,quality=quality,cues=cues,code0=code0,code1=code1,columns=np.array(COLS),weights=weights,events=np.array(json.dumps(eventlog))),m
def job(s,w,reg,out):
    rows=[]
    for arm in ARMS:
        a,m=run(s,w,reg,arm);f=pathlib.Path(out)/f"{arm}_{w}_s{s}_r{reg}.npz";np.savez_compressed(f,**a);rows.append(dict(seed=s,world=w,regen=reg,arm=arm,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),**m))
    return rows
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",required=True,type=pathlib.Path);a=p.parse_args();a.out.mkdir(exist_ok=True);assert not list(a.out.glob("*.npz"))
    root=pathlib.Path(__file__).resolve().parents[1];start=time.time();commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip();rows=[]
    with cf.ProcessPoolExecutor(max_workers=10) as ex:
        fs={ex.submit(job,s,w,r,str(a.out)):(s,w,r) for s in SEEDS for w in WORLDS for r in REGEN}
        for f in cf.as_completed(fs):rows+=f.result();print(len(rows),"/192",fs[f],flush=True)
    out={}
    for w in WORLDS:
        out[w]={}
        for r in REGEN:
            out[w][str(r)]={}
            for arm in ARMS:
                q=[x for x in rows if x["world"]==w and x["regen"]==r and x["arm"]==arm];assert len(q)==12
                out[w][str(r)][arm]={k:float(np.mean([x[k] for x in q])) for k in q[0] if k not in ("seed","world","regen","arm","sha256")}
    result=dict(commit=commit,seconds=time.time()-start,rows=rows,arms=out);(a.out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False));print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2),flush=True)
if __name__=="__main__":main()
