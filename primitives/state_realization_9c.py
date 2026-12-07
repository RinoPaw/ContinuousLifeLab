"""9C-REALIZATION: construct recursive operators by ERA from empirical FIR."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time
T=2400; L=81; FIRST=640; STEP=200; SEEDS=range(298,310)
WORLDS=("sharp","smooth","rotation","switch")
ARMS=("fir","rank2","select_rank","hybrid")
RANKS=(1,2,3,4,6,8,12,16,24,32,40)
def rng(s,k):return np.random.default_rng(np.random.SeedSequence([s,k]))
def plant(s,world,n,tag):
    r=rng(s,1);d=int(r.integers(8,23));alpha=float(r.uniform(.82,.94));rho=float(r.uniform(.86,.95));omega=float(r.uniform(.14,.45))
    g=rng(s,tag);u=g.uniform(-.8,.8,n);hold=np.repeat(g.uniform(-.8,.8,(n+7)//8),8)[:n];u=np.where((np.arange(n)//40)%2==0,u,hold)
    noise=rng(s,tag+1).normal(0,.04,n);y=np.empty(n);delay=0.;smooth=0.;z=np.zeros(2);rot=rho*np.array([[np.cos(omega),-np.sin(omega)],[np.sin(omega),np.cos(omega)]])
    for t in range(n):
        delay=.6*delay+(.7*u[t-d] if t>=d else 0.)
        smooth=alpha*smooth+.25*u[t];z=rot@z+np.array([.25*u[t],0.])
        v=delay if world=="sharp" or (world=="switch" and t<1200) else smooth if world=="smooth" else z[0]
        y[t]=v+noise[t]
    return u,y,np.array([d,alpha,rho,omega])
def design(u):
    return np.lib.stride_tricks.sliding_window_view(np.r_[np.zeros(L-1),u],L)[:,::-1].copy()
def fir_fit(X,y):
    F=np.column_stack((np.ones(len(X)),X));reg=.05*np.eye(L+1);reg[0,0]=1e-8
    w=np.linalg.solve(F.T@F+reg,F.T@y);return w[0],w[1:]
def realization(h,bias):
    i=np.arange(40);a=h[i[:,None]+i[None,:]+1];b=h[i[:,None]+i[None,:]+2]
    U,S,Vt=np.linalg.svd(a,full_matrices=False);out={}
    for r in RANKS:
        if S[r-1]<=1e-9:continue
        sr=np.sqrt(S[:r]);A=(U[:,:r].T@b@Vt[:r].T)/sr[:,None]/sr[None,:];radius=float(max(abs(np.linalg.eigvals(A))))
        if not np.isfinite(radius) or radius>=.999:continue
        B=sr*Vt[:r,0];C=U[0,:r]*sr
        out[r]=dict(A=A,B=B,C=C,D=float(h[0]),bias=float(bias),radius=radius)
    return out,S
def predict(model,u):
    x=np.zeros(len(model["B"]));p=np.empty(len(u))
    for t,v in enumerate(u):
        p[t]=model["bias"]+model["D"]*v+model["C"]@x;x=model["A"]@x+model["B"]*v
    return p
def count(r):return L+1 if r==0 else r*r+2*r+2
def slots(r):return L-1 if r==0 else r
def choose(scores,arm):
    ranks=[k for k in scores if k!=0]
    if arm=="fir":return 0
    if arm=="rank2":return 2 if 2 in scores else 0
    if arm=="select_rank":return min(ranks,key=lambda k:scores[k]) if ranks else 0
    return min(scores,key=lambda k:scores[k])
def run(s,world):
    u,y,truth=plant(s,world,T,10);X=design(u);testu,testy,_=plant(s,"rotation" if world=="switch" else world,480,100);testX=design(testu)
    traces={a:np.full(T,np.nan) for a in ARMS};logs={a:[] for a in ARMS};final={}
    for t in list(range(FIRST,T,STEP))+[T]:
        b,h=fir_fit(X[t-640:t-160],y[t-640:t-160]);models,sv=realization(h,b);warm=max(0,t-320);stop=min(T,t+STEP)
        predictions={0:b+X[warm:stop]@h}
        predictions.update({r:predict(m,u[warm:stop]) for r,m in models.items()})
        scores={r:80*np.log(np.mean((p[t-160-warm:t-warm]-y[t-160:t])**2)+1e-10)+.5*count(r)*np.log(160) for r,p in predictions.items()}
        for arm in ARMS:
            rank=choose(scores,arm);m=models.get(rank);record=dict(t=t,rank=rank,slots=slots(rank),coeff=count(rank),val_scores=scores,radius=None if m is None else m["radius"],impulse=h.tolist(),singular=sv.tolist(),bias=float(b))
            if m is not None:record.update(A=m["A"].tolist(),B=m["B"].tolist(),C=m["C"].tolist(),D=m["D"])
            logs[arm].append(record)
            if t<T:traces[arm][t:stop]=predictions[rank][t-warm:]
            else:
                pr=b+testX@h if rank==0 else predict(m,testu)
                final[arm]=pr
    rows={}
    for arm in ARMS:
        p=traces[arm];pr=final[arm];r=logs[arm][-1];online=p[FIRST:];assert np.isfinite(online).all() and np.isfinite(pr).all()
        met=dict(online=float(np.mean((online-y[FIRST:])**2)),late=float(np.mean((p[-400:]-y[-400:])**2)),held=float(np.mean((pr[160:]-testy[160:])**2)),slots=r["slots"],coeff=r["coeff"],rank=r["rank"],changes=sum(a["rank"]!=b["rank"] for a,b in zip(logs[arm][:-1],logs[arm][1:])),fir_fraction=float(np.mean([q["rank"]==0 for q in logs[arm][:-1]])))
        rows[arm]=(dict(u=u,y=y,truth=truth,pred=p,test_u=testu,test_y=testy,test_pred=pr,logs=np.array(json.dumps(logs[arm],allow_nan=False))),met)
    return rows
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
        for f in cf.as_completed(fs):rows+=f.result();print(len(rows),"/192",fs[f],flush=True)
    out={}
    for w in WORLDS:
        out[w]={}
        for arm in ARMS:
            q=[r for r in rows if r["world"]==w and r["arm"]==arm];assert len(q)==12
            out[w][arm]={k:float(np.mean([r[k] for r in q])) for k in q[0] if k not in ("seed","world","arm","sha256")}
    result=dict(commit=commit,seconds=time.time()-start,rows=rows,arms=out)
    (a.out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False));print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2),flush=True)
if __name__=="__main__":main()
