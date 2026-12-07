"""D26: functional credit linked to heritable expression keys."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time
import development_d24 as d24
T=3600;N=96;SEEDS=range(598,610);WORLDS=("stable","abrupt","gradual");ARMS=("public","mixed","local")
G=(0,1,0,0,2,0,0,3,3,1);C=(1,0,0);E=(2,0,0);A=(3,3,1);B=(3,2,0)
COLS="population genome copier expresser payload inert public private births deaths initial_left cohort_left A_count B_count E1_count correct probes supply decay spill private_spent".split()
def run(s,w,arm):
    r=np.random.default_rng(np.random.SeedSequence([s,1]));g=np.random.default_rng(np.random.SeedSequence([s,2]));inputs=g.integers(256,size=(T,2));pick=g.random((T,2));mix=g.random((T,2))
    prob=np.zeros(T) if w=="stable" else (np.arange(T)>=1800).astype(float) if w=="abrupt" else np.clip((np.arange(T)-1200)/1200,0,1);targets=mix<prob[:,None]
    frac=dict(public=0.,mixed=.5,local=.8)[arm];slots={};objects={};events=[];serial=0;pools=np.zeros(9);pools[0]=8.;initial=set();cohort=None;turn1=turn2=None;tr=np.zeros((T,len(COLS)));pt=np.zeros((T,9));pl=np.full((T,2,5),-1,int);tables={}
    def table(b):
        if b not in tables:tables[b]=bytes.fromhex(d24.function(b))
        return tables[b]
    ta,tb=table(A),table(B)
    def birth(j,b,t,a=-1,p=-1,mutation=None,tag=0,paid=0.):
        nonlocal serial
        i=serial;serial+=1;slots[j]=i;objects[i]=(b,tag);events.append([t,"birth",i,j,list(b),a,p,mutation,tag,paid]);return i
    for b,n in ((G,12),(C,12),(E,24),(A,16)):
        for _ in range(n):initial.add(birth(len(slots),b,-1))
    for t in range(T):
        born=dead=correct=probes=0;spent=0.
        for j in list(slots):
            if r.random()<.006:
                i=slots.pop(j);events.append([t,"death",i,j]);dead+=1
        ps=[i for i in slots.values() if d24.role(objects[i][0])==3];inc=np.zeros(9)
        if ps:
            for k in range(2):
                i=ps[min(int(pick[t,k]*len(ps)),len(ps)-1)];b,tag=objects[i];x=int(inputs[t,k]);y=table(b)[x];ok=int(y==(tb if targets[t,k] else ta)[x]);correct+=ok;probes+=1;pl[t,k]=[i,x,y,ok,tag];inc[0]+=.5*ok*(1-frac);inc[tag+1]+=.5*ok*frac
        decay=.01*pools.sum();pools*=.99;supply=inc.sum();room=max(0.,8.-pools.sum());scale=min(1.,room/supply) if supply else 1.;spill=supply*(1-scale);pools+=scale*inc
        for _ in range(24):
            if pools.sum()<1-1e-10 or len(slots)>=N or len(slots)<2:break
            ks=list(slots);a,b=r.choice(len(ks),2,replace=False);aid,bid=slots[ks[a]],slots[ks[b]];x,_=objects[aid];y,_=objects[bid]
            if d24.role(y)!=0 or d24.role(x) not in (1,2):continue
            mut=None;tag=0
            if x[0]==1:out=list(y)
            else:
                h=1+3*int(r.integers(3));out=[y[h],y[h+1]^x[1],y[h+2]^x[1]]
                if out[0]==2:
                    if r.random()<.03:
                        k=int(r.integers(3));out[1]^=1<<k;mut=["expression",1,k]
                if d24.role(tuple(out))==3:tag=x[1]
            key=x[1]+1 if x[0]==2 and d24.role(tuple(out)) in (2,3) else 0
            paid=min(1.,pools[key]) if key else 0.
            if pools[0]+paid<1-1e-10:continue
            pools[key]-=paid;pools[0]-=1-paid;spent+=paid
            vacant=sorted(set(range(N))-set(slots));j=int(vacant[int(r.integers(len(vacant)))]);birth(j,tuple(out),t,aid,bid,mut,tag,paid);born+=1
        live=set(slots.values());left=len(live&initial)
        if turn1 is None and not left:turn1=t;cohort=live.copy()
        cl=-1 if cohort is None else len(live&cohort)
        if turn1 is not None and t>turn1 and turn2 is None and cl==0:turn2=t
        counts=np.zeros(5,int);ac=bc=e1=0
        for i in live:
            b,_=objects[i];k=d24.role(b);counts[k]+=1
            if k==3:ac+=int(table(b)==ta);bc+=int(table(b)==tb)
            if k==2:e1+=int(b[1]==1)
        pt[t]=pools;tr[t]=[len(live),*counts,pools[0],pools[1:].sum(),born,dead,left,cl,ac,bc,e1,correct,probes,supply,decay,spill,spent]
    complete=(tr[:,1:5]>0).all(1);post=tr[2400:];m=dict(turn1=T if turn1 is None else turn1,turn2=T if turn2 is None else turn2,final_population=int(tr[-1,0]),final_complete=bool(complete[-1]),extinct=bool(tr[-1,0]==0),final_B=bool(tr[-1,13]),final_E1=bool(tr[-1,14]),post_population=float(post[:,0].mean()),post_correct=float(post[:,15].mean()/2),post_B_presence=float((post[:,13]>0).mean()),post_E1_fraction=float(post[:,14].sum()/max(1.,post[:,3].sum())),post_supply=float(post[:,17].mean()),private_spent=float(tr[:,20].sum()),births=int(tr[:,8].sum()),deaths=int(tr[:,9].sum()),pre_correct=float(tr[:1200,15].mean()/2))
    return dict(trace=tr,columns=np.array(COLS),events=np.array(json.dumps(events)),pools=pt,probes=pl,inputs=inputs,targets=targets),m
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
