"""D27: complementary resources for reproductive organization."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time
import development_d24 as d24
T=3600;N=96;SEEDS=range(610,622);WORLDS=("balanced","skew","erase");ARMS=("pooled","paired","roles")
G=(0,1,0,0,2,0,0,3,3,1);C=(1,0,0);E=(2,0,0);F=(2,1,1);A=(3,3,1);B=(3,2,0)
COLS="population genome copier expresser payload inert resourceA resourceB births deaths forced initial_left cohort_left A_count B_count E0_count E1_count correctA correctB offeredA offeredB supplyA supplyB decay spill costA costB".split()
def run(s,w,arm):
    r=np.random.default_rng(np.random.SeedSequence([s,1]));g=np.random.default_rng(np.random.SeedSequence([s,2]));inputs=g.integers(256,size=(T,4));pick=g.random((T,4));mix=g.random((T,4))
    prob=np.full(T,.5)
    if w=="skew":prob[1800:]=.25
    targets=mix<prob[:,None];slots={};objects={};events=[];serial=0;pool=np.array([8.,0.]) if arm=="pooled" else np.array([4.,4.]);cap=np.array([8.,0.]) if arm=="pooled" else np.array([4.,4.])
    initial=set();cohort=None;turn1=turn2=None;tr=np.zeros((T,len(COLS)));pl=np.full((T,4,4),-1,int);tables={}
    def table(b):
        if b not in tables:tables[b]=bytes.fromhex(d24.function(b))
        return tables[b]
    ta,tb=table(A),table(B)
    def birth(j,b,t,a=-1,p=-1,mutation=None,paid=None):
        nonlocal serial
        i=serial;serial+=1;slots[j]=i;objects[i]=b;events.append([t,"birth",i,j,list(b),a,p,mutation,paid]);return i
    for b,n in ((G,12),(C,12),(E,12),(F,12),(A,8),(B,8)):
        for _ in range(n):initial.add(birth(len(slots),b,-1))
    for t in range(T):
        born=dead=forced=0;spent=np.zeros(2);correct=np.zeros(2,int);offered=np.bincount(targets[t].astype(int),minlength=2)
        for j in list(slots):
            i=slots[j];b=objects[i];kill=w=="erase" and t==1800 and ((d24.role(b)==2 and b[1]==1) or (d24.role(b)==3 and table(b)==tb))
            if kill or r.random()<.006:
                slots.pop(j);events.append([t,"death",i,j,int(kill)]);dead+=1;forced+=int(kill)
        ps=[i for i in slots.values() if d24.role(objects[i])==3]
        if ps:
            for k in range(4):
                i=ps[min(int(pick[t,k]*len(ps)),len(ps)-1)];x=int(inputs[t,k]);y=table(objects[i])[x];q=int(targets[t,k]);ok=int(y==(tb if q else ta)[x]);correct[q]+=ok;pl[t,k]=[i,x,y,ok]
        supply=.5*correct;inc=np.array([supply.sum(),0.]) if arm=="pooled" else supply.copy()
        decay=.01*pool.sum();pool*=.99;raw=pool+inc;spill=float(np.maximum(0.,raw-cap).sum());pool=np.minimum(raw,cap)
        for _ in range(24):
            if pool.sum()<1-1e-10 or len(slots)>=N or len(slots)<2:break
            ks=list(slots);a,b=r.choice(len(ks),2,replace=False);aid,bid=slots[ks[a]],slots[ks[b]];x=objects[aid];y=objects[bid]
            if d24.role(y)!=0 or d24.role(x) not in (1,2):continue
            mut=None
            if x[0]==1:out=list(y)
            else:
                h=1+3*int(r.integers(3));out=[y[h],y[h+1]^x[1],y[h+2]^x[1]]
                if out[0]==2 and r.random()<.03:
                    k=int(r.integers(3));out[1]^=1<<k;mut=["expression",1,k]
            k=d24.role(tuple(out));cost=np.array([1.,0.]) if arm=="pooled" else np.array([.5,.5]) if arm=="paired" else np.array([1.,0.]) if k in (0,1) else np.array([0.,1.])
            if np.any(pool<cost-1e-10):continue
            pool-=cost;spent+=cost
            vacant=sorted(set(range(N))-set(slots));j=int(vacant[int(r.integers(len(vacant)))]);birth(j,tuple(out),t,aid,bid,mut,cost.tolist());born+=1
        live=set(slots.values());left=len(live&initial)
        if turn1 is None and not left:turn1=t;cohort=live.copy()
        cl=-1 if cohort is None else len(live&cohort)
        if turn1 is not None and t>turn1 and turn2 is None and cl==0:turn2=t
        counts=np.zeros(5,int);ac=bc=e0=e1=0
        for i in live:
            b=objects[i];k=d24.role(b);counts[k]+=1
            if k==3:ac+=int(table(b)==ta);bc+=int(table(b)==tb)
            if k==2:e0+=int(b[1]==0);e1+=int(b[1]==1)
        tr[t]=[len(live),*counts,*pool,born,dead,forced,left,cl,ac,bc,e0,e1,*correct,*offered,*supply,decay,spill,*spent]
    complete=(tr[:,1:5]>0).all(1);both=(tr[:,13:15]>0).all(1);post=tr[2400:];hit=np.flatnonzero(tr[1800:,14]>0);p2=np.arange(T)>=turn2 if turn2 is not None else np.zeros(T,bool)
    m=dict(turn1=T if turn1 is None else turn1,turn2=T if turn2 is None else turn2,final_population=int(tr[-1,0]),final_complete=bool(complete[-1]),extinct=bool(tr[-1,0]==0),final_both=bool(both[-1]),final_B=bool(tr[-1,14]),post2_both=float(both[p2].mean()) if p2.any() else 0.,post_both=float(both[2400:].mean()),post_population=float(post[:,0].mean()),post_correctA=float(post[:,17].sum()/max(1,post[:,19].sum())),post_correctB=float(post[:,18].sum()/max(1,post[:,20].sum())),post_A_count=float(post[:,13].mean()),post_B_count=float(post[:,14].mean()),post_E1_fraction=float(post[:,16].sum()/max(1,post[:,3].sum())),recovery_B=int(hit[0]) if len(hit) else 1800,forced_deaths=int(tr[:,10].sum()),births=int(tr[:,8].sum()),deaths=int(tr[:,9].sum()))
    return dict(trace=tr,columns=np.array(COLS),events=np.array(json.dumps(events)),probes=pl,inputs=inputs,targets=targets),m
def job(s,w,arm,out):
    a,m=run(s,w,arm);f=pathlib.Path(out)/f"{arm}_{w}_s{s}.npz";np.savez_compressed(f,**a);return dict(seed=s,world=w,arm=arm,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),**m)
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",required=True,type=pathlib.Path);a=p.parse_args();a.out.mkdir(exist_ok=True);assert not list(a.out.glob("*.npz"))
    root=pathlib.Path(__file__).resolve().parents[1];start=time.time();commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip();rows=[]
    with cf.ProcessPoolExecutor(max_workers=10) as ex:
        fs={ex.submit(job,s,w,k,str(a.out)):(s,w,k) for s in SEEDS for w in WORLDS for k in ARMS}
        for f in cf.as_completed(fs):rows.append(f.result());print(len(rows),"/108",fs[f],flush=True)
    out={}
    for w in WORLDS:
        out[w]={}
        for arm in ARMS:
            q=[r for r in rows if r["world"]==w and r["arm"]==arm];assert len(q)==12
            out[w][arm]={k:float(np.mean([r[k] for r in q])) for k in q[0] if k not in ("seed","world","arm","sha256")}
    result=dict(commit=commit,seconds=time.time()-start,rows=rows,arms=out);(a.out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False));print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2),flush=True)
if __name__=="__main__":main()
