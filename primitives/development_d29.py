"""D29: demand-sensitive distributed reconstruction."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time,itertools
T=3600;PH=1800;N=48;P=251;SEEDS=range(634,646);WORLDS=("stable","erase1","erase2");ARMS=("random","indexed","balanced","repair")
COLS="units descriptors tokens births unit_deaths descriptor_deaths consumed emitted derived forced_units forced_desc initial_left cohort_left n0 n1 n2 valid0 valid1 valid2 supply spill emission_cost repair_cost birth_cost probes".split()
def value(b,x):return (b[0]+b[1]*x+b[2]*x*x)%P
def interpolate(points):
    out=[0,0,0]
    for i,(x,y) in enumerate(points):
        u,v=[p[0] for j,p in enumerate(points) if j!=i];f=y*pow(((x-u)*(x-v))%P,-1,P)%P
        for j,k in enumerate((u*v,-u-v,1)):out[j]=(out[j]+f*k)%P
    return tuple(out)
def run(s,w,arm):
    g=np.random.default_rng(np.random.SeedSequence([s,1]));r=np.random.default_rng(np.random.SeedSequence([s,2]));a=tuple(map(int,g.integers(P,size=3)));b=tuple(map(int,g.integers(P,size=3)));truth=(a,b,tuple((x+y)%P for x,y in zip(a,b)))
    U={};D={};serial=0;ev=[];initial=set();cohort=None;turn1=turn2=None;tokens=12.;cap=96
    tr=np.zeros((T,len(COLS)));pl=np.full((T,3,4),-1,int)
    def new(kind,record,t,src,why):
        nonlocal serial
        i=serial;serial+=1;(U if kind=="u" else D)[i]=record;ev.append([t,"new",kind,i,list(record),list(src),why]);return i
    def remove(kind,i,t,why):
        (U if kind=="u" else D).pop(i);ev.append([t,"remove",kind,i,why])
    for tag,c in enumerate(truth):
        for _ in range(12):initial.add(new("u",(tag,*c),-1,[],"seed"))
    for t in range(T):
        raw=tokens+1.3;spill=max(0.,raw-12.);tokens=min(12.,raw);born=ud=dd=used=emit=derived=fu=fd=probes=0;ec=rc=bc=0.
        erase=(1,) if w=="erase1" else (1,2) if w=="erase2" else ()
        for kind,store,rate in (("u",U,.008),("d",D,.02)):
            for i in list(store):
                kill=t==PH and store[i][0] in erase
                if kill or r.random()<rate:
                    remove(kind,i,t,"erase" if kill else "decay")
                    if kind=="u":ud+=1;fu+=int(kill)
                    else:dd+=1;fd+=int(kill)
        if U:
            ids=list(U)
            for k in range(3):
                if arm in ("balanced","repair"):
                    uc=np.bincount([v[0] for v in U.values()],minlength=3);dc=[len({v[1] for v in D.values() if v[0]==j}) for j in range(3)]
                    avail=[j for j in range(3) if uc[j]>0];score=min((dc[j],uc[j]) for j in avail);tags=[j for j in avail if (dc[j],uc[j])==score];tag=tags[int(r.integers(len(tags)))];cand=[i for i in ids if U[i][0]==tag];i=cand[int(r.integers(len(cand)))]
                else:i=ids[int(r.integers(len(ids)))]
                tag,*c=U[i];x=int(g.integers(8));y=value(c,x);pl[t,k]=[i,x,y,tag];probes+=1
                cost=.2
                if len(D)<cap and tokens>=cost-1e-10:
                    rec=(tag,x,y);new("d",rec,t,[i],"emit");tokens-=cost;ec+=cost;emit+=1
        if arm in ("random","indexed","balanced","repair") and len(D)>=2 and len(D)<cap and tokens>=.2-1e-10:
            ids=list(D)
            if arm=="repair":
                groups={}
                for i,(tag,x,y) in D.items():groups.setdefault((tag,x),[]).append(i)
                uc=np.bincount([v[0] for v in U.values()],minlength=3);dc=[sum((j,x) in groups for x in range(8)) for j in range(3)]
                cand=[]
                for tag in range(3):
                    a,b=[j for j in range(3) if j!=tag]
                    for x in range(8):
                        if (tag,x) not in groups and (a,x) in groups and (b,x) in groups:cand.append((tag,x,a,b))
                if cand:
                    score=min((uc[j],dc[j]) for j,x,a,b in cand);cand=[v for v in cand if (uc[v[0]],dc[v[0]])==score];tag,x,a,b=cand[int(r.integers(len(cand)))];ii=groups[a,x];jj=groups[b,x];i=ii[int(r.integers(len(ii)))];j=jj[int(r.integers(len(jj)))];y=D[i][2];q=D[j][2];out=(y+q)%P if tag==2 else ((y-q) if a==2 else (q-y))%P
                    new("d",(tag,x,out),t,[i,j],"derive");tokens-=.2;rc+=.2;derived+=1
            else:
                for _ in range(6):
                    i,j=map(int,r.choice(ids,2,replace=False));a,x,y=D[i];b,z,q=D[j]
                    if a==b or x!=z:continue
                    d=3-a-b;out=(y+q)%P if d==2 else ((y-q) if a==2 else (q-y))%P
                    new("d",(d,x,out),t,[i,j],"derive");tokens-=.2;rc+=.2;derived+=1;break
        if len(U)<N and tokens>=1-1e-10 and len(D)>=3:
            ids=list(D);groups={}
            if arm!="random":
                for i,(tag,x,y) in D.items():groups.setdefault(tag,{}).setdefault(x,[]).append(i)
                eligible=[j for j,g in groups.items() if len(g)>=3]
                if arm in ("balanced","repair") and eligible:
                    uc=np.bincount([v[0] for v in U.values()],minlength=3);least=min(uc[j] for j in eligible);eligible=[j for j in eligible if uc[j]==least]
            for _ in range(16 if arm=="random" else 1):
                if arm=="random":chosen=list(map(int,r.choice(ids,3,replace=False)))
                elif eligible:
                    tag=eligible[int(r.integers(len(eligible)))];group=groups[tag];xs=r.choice(list(group),3,replace=False);chosen=[group[x][int(r.integers(len(group[x])))] for x in xs]
                else:break
                records=[D[i] for i in chosen];tag=records[0][0]
                if any(v[0]!=tag for v in records) or len({v[1] for v in records})!=3:continue
                record=(tag,*interpolate([v[1:] for v in records]))
                new("u",record,t,chosen,"assemble")
                for i in chosen:remove("d",i,t,"consume")
                used+=len(chosen);tokens-=1.;bc+=1.;born+=1;break
        live=set(U)|set(D);left=len(live&initial)
        if turn1 is None and left==0:turn1=t;cohort=live.copy()
        cl=-1 if cohort is None else len(live&cohort)
        if turn1 is not None and t>turn1 and turn2 is None and cl==0:turn2=t
        counts=np.zeros(3,int);valid=np.zeros(3,int)
        for tag,*c in U.values():counts[tag]+=1;valid[tag]+=int(tuple(c)==truth[tag])
        tr[t]=[len(U),len(D),tokens,born,ud,dd,used,emit,derived,fu,fd,left,cl,*counts,*valid,1.3,spill,ec,rc,bc,probes]
    both=(tr[:,16:19]>0).all(1);post=tr[2400:];p2=np.arange(T)>=turn2 if turn2 is not None else np.zeros(T,bool);h=np.flatnonzero(tr[PH:,17]>0);allh=np.flatnonzero(both[PH:])
    m=dict(turn1=T if turn1 is None else turn1,turn2=T if turn2 is None else turn2,final_units=int(tr[-1,0]),final_descriptors=int(tr[-1,1]),final_all=bool(both[-1]),final_tag1=bool(tr[-1,17]),extinct=bool(tr[-1,0]==0 and tr[-1,1]==0),post_all=float(both[2400:].mean()),post2_all=float(both[p2].mean()) if p2.any() else 0.,post_units=float(post[:,0].mean()),post_valid1=float(post[:,17].mean()),recovery1=int(h[0]) if len(h) else PH,recovery_all=int(allh[0]) if len(allh) else PH,forced_units=int(tr[:,9].sum()),forced_desc=int(tr[:,10].sum()),pre_all=bool(both[PH-1]),births=int(tr[:,3].sum()),unit_deaths=int(tr[:,4].sum()),emitted=int(tr[:,7].sum()),derived=int(tr[:,8].sum()),invalid_units=int((tr[:,13:16]-tr[:,16:19]).sum()))
    return dict(trace=tr,columns=np.array(COLS),events=np.array(json.dumps(ev)),probes=pl,truth=np.array(truth)),m
def job(s,w,arm,out):
    a,m=run(s,w,arm);f=pathlib.Path(out)/f"{arm}_{w}_s{s}.npz";np.savez_compressed(f,**a);return dict(seed=s,world=w,arm=arm,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),**m)
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",required=True,type=pathlib.Path);a=p.parse_args();a.out.mkdir(exist_ok=True);assert not list(a.out.glob("*.npz"))
    root=pathlib.Path(__file__).resolve().parents[1];start=time.time();commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip();rows=[]
    with cf.ProcessPoolExecutor(max_workers=10) as ex:
        fs={ex.submit(job,s,w,k,str(a.out)):(s,w,k) for s in SEEDS for w in WORLDS for k in ARMS}
        for f in cf.as_completed(fs):rows.append(f.result());print(len(rows),"/144",fs[f],flush=True)
    out={}
    for w in WORLDS:
        out[w]={}
        for arm in ARMS:
            q=[r for r in rows if r["world"]==w and r["arm"]==arm];assert len(q)==12
            out[w][arm]={k:float(np.mean([r[k] for r in q])) for k in q[0] if k not in ("seed","world","arm","sha256")}
    result=dict(commit=commit,seconds=time.time()-start,rows=rows,arms=out);(a.out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False));print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2),flush=True)
if __name__=="__main__":main()
