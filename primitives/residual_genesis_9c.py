"""9C-DEFLATION: grow and remove residual state operators."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time
import state_realization_9c as era
T=3200;PH=800;FIRST=400;STEP=100
SEEDS=range(358,370);WORLDS=("additive","return","nonlinear");ARMS=("fresh","deflate","recall");RANKS=(1,2,3,4,6,8)
def rng(s,k):return np.random.default_rng(np.random.SeedSequence([s,k]))
def plant(s,w,n,tag,phase=None):
    r=rng(s,1);a=r.uniform(.75,.90);rho=r.uniform(.8,.92);om=r.uniform(.18,.45);c=r.uniform(.35,.65)
    rot=rho*np.array([[np.cos(om),-np.sin(om)],[np.sin(om),np.cos(om)]])
    g=rng(s,tag);u=g.uniform(-.8,.8,n);hold=np.repeat(g.uniform(-.8,.8,(n+7)//8),8)[:n];u=np.where((np.arange(n)//40)%2==0,u,hold)
    v=0.;z=np.zeros(2);x=0.;aout=np.empty((n,3))
    for t,q in enumerate(u):
        v=a*v+.25*q;z=rot@z+np.array([.25*q,0.]);x=c*x+.25*q;aout[t]=[v,z[0],x]
    A,B,C=aout.T
    vals={"additive":[A,A+B,B,A+B],"return":[A,B,C,A],"nonlinear":[A,A+B,A+B**2,A]}[w]
    idx=np.full(n,phase,int) if phase is not None else np.arange(n)//PH
    y=np.array(vals)[idx,np.arange(n)]+rng(s,tag+1).normal(0,.04,n)
    return u,y,aout,np.array([a,rho,om,c])
def pack(m):return {k:v.tolist() if isinstance(v,np.ndarray) else v for k,v in m.items()}
def ident(m):
    return hashlib.sha256(json.dumps(pack(m),sort_keys=True).encode()).hexdigest()[:16]
def coeff(ms):return sum(era.count(len(m["B"])) for m in ms)
def dim(ms):return sum(len(m["B"]) for m in ms)
def mult(ms):return sum(len(m["B"])**2+2*len(m["B"])+1 for m in ms)
def out(ms,u):
    return sum((era.predict(m,u) for m in ms),np.zeros(len(u)))
def spawn(X,y):
    b,h=era.fir_fit(X,y);ms,_=era.realization(h,b);return [ms[r] for r in RANKS if r in ms]
def audit(u,y,active,archive,arm):
    # Input/observation window only; no future observations.
    lo=len(u)-400;mid=len(u)-100;X=era.design(u);cache={}
    def pred(m):
        k=ident(m)
        if k not in cache:cache[k]=era.predict(m,u)
        return cache[k]
    def sumout(ms):return sum((pred(m) for m in ms),np.zeros(len(u)))
    opts=[("keep",active)];opts.extend(("replace",[m]) for m in spawn(X[lo:mid],y[lo:mid]))
    if arm!="fresh":
        opts.extend(("drop",active[:i]+active[i+1:]) for i in range(len(active)))
        if active and len(active)<3:
            resid=y[lo:mid]-sumout(active)[lo:mid]
            opts.extend(("add",active+[m]) for m in spawn(X[lo:mid],resid))
    if arm=="recall":
        ids={ident(m) for m in active}
        for m in archive:
            if ident(m) not in ids:
                opts.append(("recall",[m]))
                if active and len(active)<3:opts.append(("recall_add",active+[m]))
    scores=[50*np.log(np.mean((sumout(ms)[mid:]-y[mid:])**2)+1e-10)+.5*coeff(ms)*np.log(100) for _,ms in opts]
    j=int(np.argmin(scores));kind,ms=opts[j]
    return kind,ms,float(scores[j]),len(opts)
def init(ms,u):
    zs=[]
    for m in ms:
        z=np.zeros(len(m["B"]))
        for v in u:z=m["A"]@z+m["B"]*v
        zs.append(z)
    return zs
def step(ms,zs,v):
    p=0.
    for i,m in enumerate(ms):
        z=zs[i];p+=m["bias"]+m["D"]*v+m["C"]@z;zs[i]=m["A"]@z+m["B"]*v
    return p
def run(s,w,arm):
    u,y,components,truth=plant(s,w,T,10);active=[];archive=[];zs=[];last={};pred=np.zeros(T);dims=np.zeros(T,int);cost=np.zeros(T,int);logs=[];probes=[];py=[];pp=[];pu=[];history={};streak={}
    for t in range(T+1):
        if t>=FIRST and t%STEP==0:
            start=max(0,t-560);oldids=[ident(m) for m in active]
            kind,new,score,nopts=audit(u[start:t],y[start:t],active,archive,arm)
            ids=[ident(m) for m in new]
            if ids!=oldids:zs=init(new,u[start:t])
            active=new
            if arm=="recall":
                streak={k:streak.get(k,0)+1 for k in ids}
                for m in active:
                    k=ident(m)
                    if streak[k]>=2 and k not in {ident(a) for a in archive}:
                        archive.append(m)
                        if len(archive)>8:archive.pop(0)
            for m in active+archive:history[ident(m)]=pack(m)
            logs.append(dict(t=t,kind=kind,ids=ids,archive=[ident(m) for m in archive],score=score,nopts=nopts,dim=dim(active),coeff=coeff(active),archive_coeff=coeff(archive)))
            if t%PH==0:
                phase=t//PH-1;tu,ty,*_=plant(s,w,480,100+2*phase,phase);p=out(active,tu)
                probes.append(dict(phase=phase,ids=ids,mse=float(np.mean((p[160:]-ty[160:])**2))));pu.append(tu);py.append(ty);pp.append(p)
        if t==T:break
        pred[t]=step(active,zs,u[t]);dims[t]=dim(active);cost[t]=mult(active)
    m=dict(online=float(np.mean((pred[FIRST:]-y[FIRST:])**2)),mean_dim=float(dims[FIRST:].mean()),mean_mult=float(cost[FIRST:].mean()),archive=len(archive),archive_coeff=coeff(archive),final_dim=dim(active),add=sum(q["kind"]=="add" for q in logs),drop=sum(q["kind"]=="drop" for q in logs),recalls=sum(q["kind"].startswith("recall") for q in logs))
    for p in range(4):
        lo=max(FIRST,p*PH);hi=(p+1)*PH;m[f"phase{p}"]=float(np.mean((pred[lo:hi]-y[lo:hi])**2));m[f"probe{p}"]=probes[p]["mse"]
        if p:m[f"early{p}"]=float(np.mean((pred[lo:lo+300]-y[lo:lo+300])**2))
    return dict(u=u,y=y,components=components,truth=truth,pred=pred,dims=dims,mult=cost,logs=np.array(json.dumps(logs)),models=np.array(json.dumps(history)),probes=np.array(json.dumps(probes)),probe_u=np.array(pu),probe_y=np.array(py),probe_pred=np.array(pp)),m
def job(s,w,outdir):
    rows=[]
    for arm in ARMS:
        a,m=run(s,w,arm);f=pathlib.Path(outdir)/f"{arm}_{w}_s{s}.npz";np.savez_compressed(f,**a)
        rows.append(dict(seed=s,world=w,arm=arm,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),**m))
    return rows
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",required=True,type=pathlib.Path);a=p.parse_args();a.out.mkdir(exist_ok=True);assert not list(a.out.glob("*.npz"))
    root=pathlib.Path(__file__).resolve().parents[1];start=time.time();commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip();rows=[]
    with cf.ProcessPoolExecutor(max_workers=10) as ex:
        fs={ex.submit(job,s,w,str(a.out)):(s,w) for s in SEEDS for w in WORLDS}
        for f in cf.as_completed(fs):rows+=f.result();print(len(rows),"/108",fs[f],flush=True)
    result=dict(commit=commit,seconds=time.time()-start,rows=rows,arms={})
    for w in WORLDS:
        result["arms"][w]={}
        for arm in ARMS:
            q=[r for r in rows if r["world"]==w and r["arm"]==arm];assert len(q)==12
            result["arms"][w][arm]={k:float(np.mean([r[k] for r in q])) for k in q[0] if k not in ("seed","world","arm","sha256")}
    (a.out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False));print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2),flush=True)
if __name__=="__main__":main()
