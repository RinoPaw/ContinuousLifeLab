"""D15 variable-length replay and graph-guided action skills."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time
T=4800;SEEDS=range(466,478);WORLDS=("stable","switch");DIFF=("short","long")
ARMS=("primitive","replay","guarded","graph")
BASAL=.011;PRICE=.004;OPEN=24;HI=.065;LO=.012;REG=.085
COLS="alive energy action intake cost spill ledger stock0 stock1 timer0 timer1 progress0 progress1 obs0 obs1 fresh0 fresh1 opened decision macro macro_step success explore".split()
def rng(s,k):return np.random.default_rng(np.random.SeedSequence([s,k]))
def world(s,w,d):
    r=rng(s,1);q=np.empty((T,2),bool);q[0]=r.random(2)<.5;flip=r.random((T,2))<.06
    for t in range(1,T):q[t]=q[t-1]^flip[t]
    cue=q^(r.random((T,2))>.65);g=rng(s,2);lo=2 if d=="short" else 4
    def draw():return tuple(int(x) for x in g.integers(0,3,int(g.integers(lo,lo+2))))
    a=[draw(),draw()];b=[]
    for i in range(2):
        c=draw()
        while c==a[i]:c=draw()
        b.append(c)
    return q,cue,a,b if w=="switch" else a.copy()
def features(cue,obs,fresh,timer,progress,E):
    f=np.zeros((10,80))
    for a in range(10):
        i=a%2;j=1-i;k=a//2*16
        f[a,k:k+16]=[1.,float(cue[i]),float(cue[j]),obs[i],obs[j],timer[i]/OPEN,timer[j]/OPEN,fresh[i],fresh[j],E/2,obs[i]*timer[i]/OPEN,float(progress[i]==0),progress[i]/5,(progress[i]/5)**2,progress[j]/5,float(cue[i])*obs[i]]
    return f/4
def run(s,w,d,arm):
    quality,cues,code0,code1=world(s,w,d);r=rng(s,4);eps=r.random(T);choice=r.random(T);tie=r.random((T,10));gt=rng(s,5).random((T,3))
    R=np.ones(2);timer=np.zeros(2,int);progress=np.zeros(2,int);obs=np.full(2,.4);fresh=np.zeros(2);E=1.6
    weights=np.zeros(80);elig=np.zeros(80);prev=None;G=0.;duration=0;gamma=.96;lam=.85
    code=code0.copy();hist=[[],[]];known=[None,None];seen=[set(),set()];queue=[];macro_site=-1;macro_id=-1;macro_step=0;running=False;cool=np.zeros(2,int)
    prob=np.full((2,6,3),.5);advance=np.zeros((2,6,3),bool);ever=np.zeros(2,bool);events=[]
    tr=np.zeros((T,len(COLS)));life=0;calls=0;successes=0;acquired=0;early=0;interrupts=0
    for t in range(T):
        if E<=0:break
        if t==2400 and w=="switch":code=code1.copy();progress[:]=0;hist=[[],[]]
        R+=REG*(1-R);obs=.94*obs+.06*.4;fresh*=.94;cue=cues[t];cool=np.maximum(cool-1,0);decision=not running;explore=False
        if decision:
            legal=np.ones(10,bool)
            for a in range(2,8):legal[a]=timer[a%2]==0
            for i in range(2):
                legal[8+i]=timer[i]==0 and ((arm=="graph" and advance[i,progress[i]].any()) or (arm in ("replay","guarded") and progress[i]==0 and known[i] is not None and cool[i]==0))
            f=features(cue,obs,fresh,timer,progress,E);ids=np.flatnonzero(legal);vals=f@weights
            if eps[t]<.15:a=int(ids[min(int(choice[t]*len(ids)),len(ids)-1)]);explore=True
            else:
                v=np.where(legal,vals,-np.inf);best=np.flatnonzero(v==v.max());a=int(best[np.argmax(tie[t,best])])
            if prev is not None:
                delta=G+gamma**duration*vals[a]-weights@prev;elig=(gamma*lam)**duration*elig+prev;weights=np.clip(weights+.12*delta*elig,-8,8)
            prev=f[a].copy();G=0.;duration=0;macro_site=-1;macro_id=-1;macro_step=0
            if a>=8:
                i=a%2;macro_site=i;calls+=1;macro_id=calls;running=True;early+=int(not ever[i])
                queue=[] if arm=="graph" else [2+2*k+i for k in known[i]]
                events.append(dict(t=t,event="call",id=calls,site=i,progress=int(progress[i]),seq=None if arm=="graph" else list(known[i]),before_success=bool(not ever[i])))
        if running:
            i=macro_site
            if arm=="graph":
                v=prob[i,progress[i]];ids=np.flatnonzero(v==v.max());k=int(ids[np.argmax(gt[t,ids])]);a=2+2*k+i
            else:a=queue.pop(0)
            macro_step+=1
        i=a%2;potential=R[i]*(1. if quality[t,i] else .25);intake=cost=0.;opened=False;success=False;old=int(progress[i])
        if a<2:
            opened=bool(timer[i]>0);intake=(HI if opened else LO)*potential;R[i]*=.90 if opened else .975
        else:
            assert timer[i]==0;cost=PRICE;k=(a-2)//2;hist[i]=(hist[i]+[k])[-6:];seq=tuple(hist[i]);target=code[i]
            success=len(seq)>=len(target) and seq[-len(target):]==target
            if success:
                learned=seq[-(old+1):];assert learned==target;timer[i]=OPEN+1;progress[i]=0;hist[i]=[];ever[i]=True
                if running:successes+=1
                if arm in ("replay","guarded") and learned!=known[i]:
                    known[i]=learned;acquired+=1;events.append(dict(t=t,event="acquire",site=i,seq=list(learned)))
            else:progress[i]=max([0]+[j for j in range(1,len(target)) if len(seq)>=j and seq[-j:]==target[:j]])
            up=success or progress[i]>old;prob[i,old,k]=.65*prob[i,old,k]+.35*float(up);advance[i,old,k]|=up
            if running:
                fail=(not up and arm in ("guarded","graph"))
                done=success or fail or (arm=="graph" and macro_step>=6) or (arm!="graph" and not queue)
                if done:
                    if fail:interrupts+=1;cool[i]=40
                    running=False;queue=[]
                    events.append(dict(t=t,event="end",id=macro_id,success=bool(success),interrupt=bool(fail),steps=macro_step))
        obs[i]=potential;fresh[i]=1.;timer=np.maximum(timer-1,0)
        raw=E+intake-BASAL-cost;spill=max(0.,raw-2.);newE=min(2.,raw);err=abs(newE-E-intake+BASAL+cost+spill);E=newE
        G+=gamma**duration*(intake-BASAL-cost)/.02;duration+=1
        if E<=0 or t==T-1:
            delta=G-weights@prev;elig=(gamma*lam)**duration*elig+prev;weights=np.clip(weights+.12*delta*elig,-8,8)
        tr[t]=[1,E,a,intake,cost,spill,err,*R,*timer,*progress,*obs,*fresh,opened,decision,macro_id,macro_step,success,explore];life=t+1
    q=tr[:life];m=dict(life=life,survive=bool(life==T and E>0),final_energy=float(E),net=float(q[:,3].sum()-BASAL*life-q[:,4].sum()),openings=int(q[:,21].sum()),macro_calls=calls,macro_success=successes,new_skills=acquired,early_calls=early,interrupts=interrupts,macro_fraction=float(np.mean(q[:,19]>0)),decisions=int(q[:,18].sum()),post_openings=int(q[2400:,21].sum()))
    return dict(trace=tr,quality=quality,cues=cues,code0=np.array(json.dumps(code0)),code1=np.array(json.dumps(code1)),columns=np.array(COLS),weights=weights,events=np.array(json.dumps(events)),prob=prob,advance=advance),m
def job(s,w,d,out):
    rows=[]
    for arm in ARMS:
        a,m=run(s,w,d,arm);f=pathlib.Path(out)/f"{arm}_{w}_{d}_s{s}.npz";np.savez_compressed(f,**a);rows.append(dict(seed=s,world=w,difficulty=d,arm=arm,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),**m))
    return rows
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",required=True,type=pathlib.Path);a=p.parse_args();a.out.mkdir(exist_ok=True);assert not list(a.out.glob("*.npz"))
    root=pathlib.Path(__file__).resolve().parents[1];start=time.time();commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip();rows=[]
    with cf.ProcessPoolExecutor(max_workers=10) as ex:
        fs={ex.submit(job,s,w,d,str(a.out)):(s,w,d) for s in SEEDS for w in WORLDS for d in DIFF}
        for f in cf.as_completed(fs):rows+=f.result();print(len(rows),"/192",fs[f],flush=True)
    out={}
    for w in WORLDS:
        out[w]={}
        for d in DIFF:
            out[w][d]={}
            for arm in ARMS:
                q=[x for x in rows if x["world"]==w and x["difficulty"]==d and x["arm"]==arm];assert len(q)==12
                out[w][d][arm]={k:float(np.mean([x[k] for x in q])) for k in q[0] if k not in ("seed","world","difficulty","arm","sha256")}
    result=dict(commit=commit,seconds=time.time()-start,rows=rows,arms=out);(a.out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False));print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2),flush=True)
if __name__=="__main__":main()
