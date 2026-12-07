"""9C-REUSE: retained empirical recursive operators and learned superposition."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time
import state_realization_9c as era
T=3200; PH=800; STEP=80; FIRST=320; L=81; SEEDS=range(310,322)
WORLDS=("ABAA","ABAB","ABmix","ABnovel");ARMS=("fresh","retain","compose")
RANKS=(1,2,3,4,6,8,12)
def rng(s,k):return np.random.default_rng(np.random.SeedSequence([s,k]))
def plant(s,world,n,tag,phase=None):
    r=rng(s,1);a=r.uniform(.82,.94);rho=r.uniform(.86,.95);om=r.uniform(.14,.45);c=r.uniform(.55,.70);mix=r.uniform(.45,1.35,(2,2))
    g=rng(s,tag);u=g.uniform(-.8,.8,n);hold=np.repeat(g.uniform(-.8,.8,(n+7)//8),8)[:n];u=np.where((np.arange(n)//40)%2==0,u,hold)
    z=np.zeros(2);m=0.;v=0.;rot=rho*np.array([[np.cos(om),-np.sin(om)],[np.sin(om),np.cos(om)]])
    comps=np.empty((n,3))
    for t,q in enumerate(u):
        m=a*m+.25*q;z=rot@z+np.array([.25*q,0.]);v=c*v+.25*q;comps[t]=[m,z[0],v]
    if world=="ABAA":weights=np.array([[1,0,0],[0,1,0],[1,0,0],[1,0,0]])
    elif world=="ABAB":weights=np.array([[1,0,0],[0,1,0],[1,0,0],[0,1,0]])
    elif world=="ABmix":weights=np.array([[1,0,0],[0,1,0],[*mix[0],0],[*mix[1],0]])
    else:weights=np.array([[1,0,0],[0,1,0],[0,0,1],[1,0,0]])
    idx=np.full(n,phase,int) if phase is not None else np.arange(n)//PH
    y=np.sum(comps*weights[idx],axis=1)+rng(s,tag+1).normal(0,.04,n)
    return u,y,comps,weights,np.array([a,rho,om,c])
def score(y,p,k):
    return .5*len(y)*np.log(np.mean((y-p)**2)+1e-10)+.5*k*np.log(len(y))
def mserialize(m):
    return {k:v.tolist() if isinstance(v,np.ndarray) else v for k,v in m.items()}
def candidates(u,X,y,t,stop,lib,arm):
    warm=max(0,t-400);lo=t-320;mid=t-80;b,h=era.fir_fit(X[lo:mid],y[lo:mid]);models,_=era.realization(h,b)
    ix=slice(lo-warm,mid-warm);iv=slice(mid-warm,t-warm)
    rows=[]
    def add(kind,rank,p,k,model=None,ids=None,w=None):
        rows.append(dict(kind=kind,rank=rank,p=p,score=float(score(y[mid:t],p[iv],k)),coeff=k,model=model,ids=ids,w=w))
    add("fir",0,b+X[warm:stop]@h,L+1,dict(bias=float(b),h=h))
    for r,m in models.items():
        if r in RANKS:add("new",r,era.predict(m,u[warm:stop]),era.count(r),m)
    ps=[era.predict(m,u[warm:stop]) for m in lib]
    if arm!="fresh":
        for j,p in enumerate(ps):add("reuse",len(lib[j]["B"]),p,1,ids=[j])
    if arm=="compose":
        for j in range(len(ps)):
            for k in range(j+1,len(ps)):
                f=np.column_stack([np.ones(len(ps[j])),ps[j],ps[k]]);a=f[ix]
                w=np.linalg.solve(a.T@a+np.diag([1e-8,.02,.02]),a.T@y[lo:mid])
                add("mix",len(lib[j]["B"])+len(lib[k]["B"]),f@w,5,ids=[j,k],w=w)
    best=min(rows,key=lambda q:q["score"]);return best,rows,warm
def deploy(q,lib,u):
    if q["kind"]=="fir":return q["model"]["bias"]+era.design(u)@q["model"]["h"],None
    if q["kind"]=="new":return era.predict(q["model"],u),None
    if q["kind"]=="reuse":return era.predict(lib[q["ids"][0]],u),None
    p0,p1=[era.predict(lib[j],u) for j in q["ids"]];w=q["w"]
    return w[0]+w[1]*p0+w[2]*p1,np.array([w[0]+w[2]*p1,w[0]+w[1]*p0])
def record(q):
    return {k:(mserialize(v) if k=="model" and v is not None else v.tolist() if isinstance(v,np.ndarray) else v) for k,v in q.items() if k!="p"}
def run(s,world,arm):
    u,y,comps,weights,truth=plant(s,world,T,10);X=era.design(u);lib=[];pred=np.full(T,np.nan);logs=[];probes=[];probe_preds=[];probe_labels=[];probe_inputs=[]
    for t in range(FIRST,T+1,STEP):
        stop=min(T,t+STEP);q,rows,warm=candidates(u,X,y,t,stop,lib,arm)
        if t%PH==0:
            phase=t//PH-1;tu,ty,*_=plant(s,world,480,100+phase*2,phase)
            pr,ab=deploy(q,lib,tu);err=float(np.mean((pr[160:]-ty[160:])**2));abl=None if ab is None else np.mean((ab[:,160:]-ty[160:])**2,axis=1).tolist()
            probes.append(dict(phase=phase,mse=err,ablation=abl,choice=record(q),library=[mserialize(m) for m in lib]));probe_preds.append(pr);probe_labels.append(ty);probe_inputs.append(tu)
        if t==T:break
        pred[t:stop]=q["p"][t-warm:];old=[r["score"] for r in rows if r["kind"]=="reuse"];logs.append(dict(t=t,choice=record(q),library=[mserialize(m) for m in lib],scores=[dict(kind=r["kind"],rank=r["rank"],score=r["score"],ids=r["ids"]) for r in rows]))
        if arm!="fresh" and q["kind"]=="new" and (not old or q["score"]+2<min(old)):
            lib.append(q["model"])
            if len(lib)>8:lib.pop(0)
    kinds=[q["choice"]["kind"] for q in logs];out=dict(online=float(np.mean((pred[FIRST:]-y[FIRST:])**2)),library=len(lib),library_coeff=sum(era.count(len(m["B"])) for m in lib),mix_fraction=kinds.count("mix")/len(kinds),reuse_fraction=kinds.count("reuse")/len(kinds))
    for p in range(4):
        lo=max(FIRST,p*PH);hi=(p+1)*PH;out[f"phase{p}"]=float(np.mean((pred[lo:hi]-y[lo:hi])**2));out[f"probe{p}"]=probes[p]["mse"]
        if p:out[f"early{p}"]=float(np.mean((pred[lo:lo+240]-y[lo:lo+240])**2))
    return dict(u=u,y=y,components=comps,weights=weights,truth=truth,pred=pred,logs=np.array(json.dumps(logs,allow_nan=False)),probes=np.array(json.dumps(probes,allow_nan=False)),probe_pred=np.array(probe_preds),probe_y=np.array(probe_labels),probe_u=np.array(probe_inputs)),out
def job(s,w,out):
    rows=[]
    for arm in ARMS:
        a,m=run(s,w,arm);f=pathlib.Path(out)/f"{arm}_{w}_s{s}.npz";np.savez_compressed(f,**a)
        rows.append(dict(seed=s,world=w,arm=arm,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),**m))
    return rows
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",type=pathlib.Path,required=True);a=p.parse_args();a.out.mkdir(exist_ok=True)
    assert not list(a.out.glob("*.npz"));root=pathlib.Path(__file__).resolve().parents[1];start=time.time();commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip();rows=[]
    with cf.ProcessPoolExecutor(max_workers=10) as ex:
        fs={ex.submit(job,s,w,str(a.out)):(s,w) for s in SEEDS for w in WORLDS}
        for f in cf.as_completed(fs):rows+=f.result();print(len(rows),"/144",fs[f],flush=True)
    out={}
    for w in WORLDS:
        out[w]={}
        for arm in ARMS:
            q=[r for r in rows if r["world"]==w and r["arm"]==arm];assert len(q)==12
            out[w][arm]={k:float(np.mean([r[k] for r in q])) for k in q[0] if k not in ("seed","world","arm","sha256")}
    result=dict(commit=commit,seconds=time.time()-start,rows=rows,arms=out)
    (a.out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False));print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2),flush=True)
if __name__=="__main__":main()
