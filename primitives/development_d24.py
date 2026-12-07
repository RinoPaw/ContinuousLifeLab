"""D24: turnover of executable strings and inherited expression keys."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time
T=2400;N=96;SEEDS=range(574,586);COPY=(0.,.02);EXPR=(0.,.005,.03)
COLS="population genome copier expresser payload inert tokens births deaths initial_left cohort_left original_function novel_functions witness_payloads".split()
def rot(x,k):
    k=k%8;return ((x<<k)|(x>>(8-k)))&255
def function(b):
    if len(b)!=3 or b[0] not in (3,4,5):return None
    op,a,k=b
    return bytes(rot(x^a,k) if op==3 else rot((x+a)&255,k) if op==4 else rot(x,k)^a for x in range(256)).hex()
def role(b):
    if len(b)==10 and b[0]==0:return 0
    if len(b)==3 and b[0] in (1,2):return b[0]
    if len(b)==3 and b[0] in (3,4,5):return 3
    return 4
def run(s,pc,pe):
    r=np.random.default_rng(s);G=(0,1,0,0,2,0,0,3,3,1);C=(1,0,0);E=(2,0,0);P=(3,3,1);orig=function(P)
    slots={};objects={};events=[];serial=0;tok=8.;initial=set();cohort=None;turn1=turn2=None;tr=np.zeros((T,len(COLS)));witness_births=0;signatures={};witness_ids=set()
    def birth(slot,b,t,actor=-1,partner=-1,mutation=None,depth=0):
        nonlocal serial,witness_births
        i=serial;serial+=1;slots[slot]=i;objects[i]=(b,depth);events.append([t,"birth",i,slot,list(b),actor,partner,mutation,depth])
        sig=signatures.setdefault(b,function(b)) if role(b)==3 else None
        if sig is not None and sig!=orig and actor>=0 and objects[actor][0][0]==2 and objects[actor][0][1]!=0 and objects[actor][1]>=2 and objects[partner][0]==G:
            witness_ids.add(i);witness_births+=1
        return i
    for b,n in ((G,12),(C,12),(E,24),(P,16)):
        for _ in range(n):initial.add(birth(len(slots),b,-1))
    for t in range(T):
        tok=min(8.,tok+.7);dead=born=0
        for j in list(slots):
            if r.random()<.006:
                i=slots.pop(j);events.append([t,"death",i,j]);dead+=1
        for _ in range(24):
            if tok<1 or len(slots)>=N or len(slots)<2:break
            ks=list(slots);a,b=r.choice(len(ks),2,replace=False);aid,bid=slots[ks[a]],slots[ks[b]];x,dep=objects[aid];y,_=objects[bid]
            if role(y)!=0 or role(x) not in (1,2):continue
            mut=None;depth=0
            if x[0]==1:
                out=list(y)
                if r.random()<pc:
                    j=int(r.integers(1,10));k=int(r.integers(3));out[j]^=1<<k;mut=["copy",j,k]
            else:
                j=1+3*int(r.integers(3));out=[y[j],y[j+1]^x[1],y[j+2]^x[1]]
                if out[0]==2:
                    if r.random()<pe:
                        k=int(r.integers(3));out[1]^=1<<k;mut=["expression",1,k]
                    if y==G and out[1]==x[1] and x[1]!=0:depth=dep+1
            vacant=sorted(set(range(N))-set(slots));j=int(vacant[int(r.integers(len(vacant)))])
            birth(j,tuple(out),t,aid,bid,mut,depth);tok-=1;born+=1
        live=set(slots.values());left=len(live&initial)
        if turn1 is None and not left:turn1=t;cohort=live.copy()
        cl=-1 if cohort is None else len(live&cohort)
        if turn1 is not None and t>turn1 and turn2 is None and cl==0:turn2=t
        counts=np.zeros(5,int);fs=set()
        for i in live:
            b,_=objects[i];k=role(b);counts[k]+=1
            if k==3:fs.add(signatures[b])
        tr[t]=[len(live),*counts,tok,born,dead,left,cl,orig in fs,len(fs-{orig}),len(live&witness_ids)]
    complete=(tr[:,1:5]>0).all(1);post=np.arange(T)>=turn2 if turn2 is not None else np.zeros(T,bool)
    m=dict(turn1=turn1 if turn1 is not None else T,turn2=turn2 if turn2 is not None else T,final_population=int(tr[-1,0]),final_complete=bool(complete[-1]),final_original=bool(tr[-1,11]),final_novel=int(tr[-1,12]),post2_complete=float(complete[post].mean()) if post.any() else 0.,post2_original=float(tr[post,11].mean()) if post.any() else 0.,post2_novel=float((tr[post,12]>0).mean()) if post.any() else 0.,witness_births=witness_births,final_witness=int(tr[-1,13]),ever_post2_witness=bool(np.any(tr[post,13]>0)),births=int(tr[:,7].sum()),deaths=int(tr[:,8].sum()))
    return dict(trace=tr,columns=np.array(COLS),events=np.array(json.dumps(events))),m
def job(s,pc,pe,out):
    a,m=run(s,pc,pe);f=pathlib.Path(out)/f"s{s}_c{pc}_e{pe}.npz";np.savez_compressed(f,**a);return dict(seed=s,copy=pc,expression=pe,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),**m)
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",required=True,type=pathlib.Path);a=p.parse_args();a.out.mkdir(exist_ok=True);assert not list(a.out.glob("*.npz"))
    root=pathlib.Path(__file__).resolve().parents[1];start=time.time();commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip();rows=[]
    with cf.ProcessPoolExecutor(max_workers=10) as ex:
        fs={ex.submit(job,s,c,e,str(a.out)):(s,c,e) for s in SEEDS for c in COPY for e in EXPR}
        for f in cf.as_completed(fs):rows.append(f.result());print(len(rows),"/72",fs[f],flush=True)
    out={}
    for c in COPY:
        for e in EXPR:
            q=[r for r in rows if r["copy"]==c and r["expression"]==e];assert len(q)==12
            out[f"{c}/{e}"]={k:float(np.mean([r[k] for r in q])) for k in q[0] if k not in ("seed","copy","expression","sha256")}
    result=dict(commit=commit,seconds=time.time()-start,rows=rows,arms=out);(a.out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False));print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2),flush=True)
if __name__=="__main__":main()
