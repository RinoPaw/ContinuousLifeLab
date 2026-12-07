"""9C-GRAPH: reuse two frozen empirical operators by interconnection."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time
import state_realization_9c as era
T=3200; PH=800; STEP=80; SEEDS=range(322,334)
WORLDS=("series","feedback","parallel","novel");ARMS=("fresh","retain","graph")
RANKS=(1,2,3,4,6,8,12)
def rng(s,k):return np.random.default_rng(np.random.SeedSequence([s,k]))
def mk(A,B,C,D):
    return dict(A=np.asarray(A),B=np.asarray(B),C=np.asarray(C),D=float(D),bias=0.,radius=float(max(abs(np.linalg.eigvals(A)))))
def serial(m,n,k=None):
    r=len(m["B"]);s=len(n["B"]);d=r+s+(k is not None)
    def step(x,u):
        a=x[:r];b=x[r:r+s];v=u if k is None else u-k*x[-1]
        y=m["C"]@a+m["D"]*v;z=n["C"]@b+n["D"]*y
        xp=np.r_[m["A"]@a+m["B"]*v,n["A"]@b+n["B"]*y]
        return (xp,z) if k is None else (np.r_[xp,z],y)
    pairs=[step(e,0.) for e in np.eye(d)];B,D=step(np.zeros(d),1.)
    return mk(np.column_stack([p[0] for p in pairs]),B,[p[1] for p in pairs],D)
def plant(s,world,n,tag,phase=None):
    r=rng(s,1);a=r.uniform(.65,.83);rho=r.uniform(.80,.91);om=r.uniform(.18,.45);ks=r.uniform(.15,.45,2);gain=r.uniform(.8,1.2,2);mix=r.uniform(.45,1.35,(2,2));delay=int(r.integers(6,18))
    rot=rho*np.array([[np.cos(om),-np.sin(om)],[np.sin(om),np.cos(om)]])
    A=mk([[a]],[.25],[a],.25);B=mk(rot,[.25,0],rot[0],.25)
    g=rng(s,tag);u=g.uniform(-.8,.8,n);hold=np.repeat(g.uniform(-.8,.8,(n+7)//8),8)[:n];u=np.where((np.arange(n)//40)%2==0,u,hold)
    pa=era.predict(A,u);pb=era.predict(B,u)
    if world=="series":out=[gain[i]*era.predict(serial(A,B),u) for i in range(2)]
    elif world=="feedback":
        ms=[serial(A,B,k) for k in ks];assert all(m["radius"]<1 for m in ms);out=[era.predict(m,u) for m in ms]
    elif world=="parallel":out=[mix[i,0]*pa+mix[i,1]*pb for i in range(2)]
    else:out=[.7*np.r_[np.zeros(delay),u[:-delay]],pa]
    comp=np.array([pa,pb,*out]);idx=np.full(n,phase,int) if phase is not None else np.arange(n)//PH
    y=comp[idx,np.arange(n)]+rng(s,tag+1).normal(0,.04,n)
    return u,y,comp,np.r_[a,rho,om,ks,gain,mix.ravel(),delay]
def score(y,p,k):
    return .5*len(y)*np.log(np.mean((y-p)**2)+1e-10)+.5*k*np.log(len(y))
def models(u,X,y,t,long=False):
    mid=t-80;lo=t-(720 if long else 320);b,h=era.fir_fit(X[lo:mid],y[lo:mid]);ms,_=era.realization(h,b)
    return dict(bias=float(b),h=h),{r:m for r,m in ms.items() if r in RANKS}
def calibrate(u,X,y,t):
    _,ms=models(u,X,y,t,True);assert ms
    return min(ms.values(),key=lambda m:score(y[t-80:t],era.predict(m,u[:t])[-80:],era.count(len(m["B"]))))
def ser(m):
    return {k:v.tolist() if isinstance(v,np.ndarray) else v for k,v in m.items()}
def bank(lib,u):
    a,b=[dict(m,bias=0.) for m in lib]
    pa=era.predict(a,u);pb=era.predict(b,u)
    out={"reuseA":pa[:,None],"reuseB":pb[:,None],"parallel":np.column_stack((pa,pb))}
    for kind,m in [("series",serial(a,b))]+[(f"feedback{k:.1f}",serial(a,b,k)) for k in np.arange(0,.61,.1)]:
        if m["radius"]<.999:out[kind]=era.predict(m,u)[:,None]
    return out
def pick(u,X,y,t,stop,features,arm):
    warm=max(0,t-400);f,ms=models(u,X,y,t);rows=[]
    def add(kind,p,k,par):
        rows.append(dict(kind=kind,p=p,score=float(score(y[t-80:t],p[t-80-warm:t-warm],k)),par=par))
    add("fir",f["bias"]+X[warm:stop]@f["h"],82,ser(f))
    for r,m in ms.items():add("new",era.predict(m,u[warm:stop]),era.count(r),ser(m))
    if arm!="fresh":
        for kind,F in features.items():
            if arm=="retain" and not kind.startswith("reuse"):continue
            x=np.column_stack((np.ones(stop-warm),F[warm:stop]));a=x[t-320-warm:t-80-warm];reg=np.eye(a.shape[1])*.02;reg[0,0]=1e-8
            w=np.linalg.solve(a.T@a+reg,a.T@y[t-320:t-80])
            add(kind,x@w,3 if kind.startswith("reuse") else 6,dict(w=w.tolist()))
    return min(rows,key=lambda q:q["score"]),warm
def deploy(q,u,F):
    m=q["par"];k=q["kind"]
    if k=="fir":return m["bias"]+era.design(u)@np.array(m["h"])
    if k=="new":return era.predict({a:np.array(v) if a in ("A","B","C") else v for a,v in m.items()},u)
    return m["w"][0]+F[k]@np.array(m["w"][1:])
def run(s,world):
    u,y,comps,truth=plant(s,world,T,10);X=era.design(u);lib=[calibrate(u,X,y,t) for t in (800,1600)];F=bank(lib,u)
    tests=[plant(s,world,480,100+2*i,i) for i in (2,3)];testF=[bank(lib,t[0]) for t in tests]
    out={}
    for arm in ARMS:
        pr=np.full(T,np.nan);logs=[];probes=[];preds=[];labels=[];inputs=[]
        for t in range(1600,T+1,STEP):
            stop=min(T,t+STEP);q,warm=pick(u,X,y,t,stop,F,arm)
            rec={k:v for k,v in q.items() if k!="p"}
            if t in (2400,3200):
                i=(t-2400)//800;tu,ty,*_=tests[i];p=deploy(q,tu,testF[i]);probes.append(dict(t=t,choice=rec,mse=float(np.mean((p[160:]-ty[160:])**2))));preds.append(p);labels.append(ty);inputs.append(tu)
            if t==T:break
            pr[t:stop]=q["p"][t-warm:];logs.append(dict(t=t,**rec))
        m=dict(online=float(np.mean((pr[1600:]-y[1600:])**2)),early2=float(np.mean((pr[1600:1840]-y[1600:1840])**2)),early3=float(np.mean((pr[2400:2640]-y[2400:2640])**2)),probe2=probes[0]["mse"],probe3=probes[1]["mse"],graph_fraction=float(np.mean([l["kind"]=="series" or l["kind"]=="parallel" or l["kind"].startswith("feedback") for l in logs])),kind2=probes[0]["choice"]["kind"],kind3=probes[1]["choice"]["kind"],library_coeff=sum(era.count(len(m["B"])) for m in lib) if arm!="fresh" else 0)
        out[arm]=(dict(u=u,y=y,components=comps,truth=truth,pred=pr,library=np.array(json.dumps([ser(m) for m in lib])),logs=np.array(json.dumps(logs)),probes=np.array(json.dumps(probes)),probe_pred=np.array(preds),probe_y=np.array(labels),probe_u=np.array(inputs)),m)
    return out
def job(s,w,out):
    rows=[]
    for arm,(a,m) in run(s,w).items():
        f=pathlib.Path(out)/f"{arm}_{w}_s{s}.npz";np.savez_compressed(f,**a)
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
            out[w][arm]={k:float(np.mean([r[k] for r in q])) for k in ("online","early2","early3","probe2","probe3","graph_fraction","library_coeff")}
    result=dict(commit=commit,seconds=time.time()-start,rows=rows,arms=out)
    (a.out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False));print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2),flush=True)
if __name__=="__main__":main()
