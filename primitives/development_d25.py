"""D25: executable payloads produce reproduction resources."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time
import development_d24 as d24
T=3600;N=96;PH=1800;SEEDS=range(586,598);WORLDS=("stable","shift","silence");ARMS=("external","random","coupled")
G=(0,1,0,0,2,0,0,3,3,1);C=(1,0,0);E=(2,0,0);A=(3,3,1);B=(3,2,0)
COLS="population genome copier expresser payload inert tokens births deaths initial_left cohort_left A_count B_count correct probes supply spill inherited_B".split()
def run(s,w,arm):
    r=np.random.default_rng(np.random.SeedSequence([s,1]));g=np.random.default_rng(np.random.SeedSequence([s,2]));inputs=g.integers(256,size=(T,2));pick=g.random((T,2));randompay=g.random((T,2))<.7
    slots={};objects={};events=[];serial=0;tok=8.;initial=set();cohort=None;turn1=turn2=None;tr=np.zeros((T,len(COLS)));witness=set();tables={};probe_log=np.full((T,2,4),-1,int)
    def table(b):
        if b not in tables:tables[b]=bytes.fromhex(d24.function(b))
        return tables[b]
    ta,tb=table(A),table(B)
    def birth(j,b,t,a=-1,p=-1,mutation=None,depth=0):
        nonlocal serial
        i=serial;serial+=1;slots[j]=i;objects[i]=(b,depth);events.append([t,"birth",i,j,list(b),a,p,mutation,depth])
        if a>=0 and d24.role(b)==3 and table(b)==tb and objects[a][0][0]==2 and objects[a][1]>=2 and objects[p][0]==G:witness.add(i)
        return i
    for b,n in ((G,12),(C,12),(E,24),(A,16)):
        for _ in range(n):initial.add(birth(len(slots),b,-1))
    for t in range(T):
        born=dead=0
        for j in list(slots):
            if r.random()<.006:
                i=slots.pop(j);events.append([t,"death",i,j]);dead+=1
        target=tb if w=="shift" and t>=PH else ta;ps=[i for i in slots.values() if d24.role(objects[i][0])==3];correct=probes=0
        if ps and not(w=="silence" and t>=PH):
            for k in range(2):
                i=ps[min(int(pick[t,k]*len(ps)),len(ps)-1)];x=int(inputs[t,k]);y=table(objects[i][0])[x];ok=int(y==target[x]);correct+=ok;probes+=1;probe_log[t,k]=[i,x,y,ok]
        supply=.7 if arm=="external" else .5*int(randompay[t].sum()) if arm=="random" else .5*correct
        spill=max(0.,tok+supply-8.);tok=min(8.,tok+supply)
        for _ in range(24):
            if tok<1 or len(slots)>=N or len(slots)<2:break
            ks=list(slots);a,b=r.choice(len(ks),2,replace=False);aid,bid=slots[ks[a]],slots[ks[b]];x,dep=objects[aid];y,_=objects[bid]
            if d24.role(y)!=0 or d24.role(x) not in (1,2):continue
            mut=None;depth=0
            if x[0]==1:out=list(y)
            else:
                j=1+3*int(r.integers(3));out=[y[j],y[j+1]^x[1],y[j+2]^x[1]]
                if out[0]==2:
                    if r.random()<.03:
                        k=int(r.integers(3));out[1]^=1<<k;mut=["expression",1,k]
                    if y==G and out[1]==x[1] and x[1]!=0:depth=dep+1
            vacant=sorted(set(range(N))-set(slots));j=int(vacant[int(r.integers(len(vacant)))]);birth(j,tuple(out),t,aid,bid,mut,depth);tok-=1;born+=1
        live=set(slots.values());left=len(live&initial)
        if turn1 is None and not left:turn1=t;cohort=live.copy()
        cl=-1 if cohort is None else len(live&cohort)
        if turn1 is not None and t>turn1 and turn2 is None and cl==0:turn2=t
        counts=np.zeros(5,int);ac=bc=0
        for i in live:
            b,_=objects[i];k=d24.role(b);counts[k]+=1
            if k==3:ac+=int(table(b)==ta);bc+=int(table(b)==tb)
        tr[t]=[len(live),*counts,tok,born,dead,left,cl,ac,bc,correct,probes,supply,spill,len(live&witness)]
    complete=(tr[:,1:5]>0).all(1);post=tr[PH:];m=dict(turn1=T if turn1 is None else turn1,turn2=T if turn2 is None else turn2,final_population=int(tr[-1,0]),final_complete=bool(complete[-1]),final_A=bool(tr[-1,11]),final_B=bool(tr[-1,12]),final_inherited_B=bool(tr[-1,17]),post_B_presence=float(np.mean(post[:,12]>0)),post_inherited_B_presence=float(np.mean(post[:,17]>0)),post_population=float(post[:,0].mean()),post_correct_rate=float(post[:,13].sum()/(2*len(post))),pre_correct_rate=float(tr[:PH,13].sum()/(2*PH)),post_supply=float(post[:,15].mean()),post_births=int(post[:,7].sum()),births=int(tr[:,7].sum()),deaths=int(tr[:,8].sum()),extinct=bool(tr[-1,0]==0))
    return dict(trace=tr,columns=np.array(COLS),events=np.array(json.dumps(events)),probes=probe_log,inputs=inputs,randompay=randompay),m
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
