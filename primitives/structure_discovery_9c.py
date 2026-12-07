"""9C: online predictive structure selection, fixed dictionary pilot."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time
T=1920; B=80; WIN=320; SEEDS=range(286,298)
WORLDS=("sharp","smooth","switch"); ARMS=("minimal","dense","grow","grow_prune")
ALPHAS=np.array([.5,.7,.8,.88,.94,.98]); D=74
NAMES=["bias","y_prev"]+[f"lag{i}" for i in range(33)]+[f"cube{i}" for i in range(33)]+[f"filter{a}" for a in ALPHAS]
def rng(s,k):return np.random.default_rng(np.random.SeedSequence([s,k]))
def stream(s,n,tag):
    r=rng(s,tag);u=r.uniform(-.8,.8,n);held=np.repeat(r.uniform(-.8,.8,(n+7)//8),8)[:n]
    return np.where((np.arange(n)//40)%2==0,u,held)
def plant(s,world,n,tag):
    r=rng(s,1);d=int(r.integers(8,23));alpha=float(r.uniform(.82,.94))
    u=stream(s,n,tag);noise=rng(s,tag+1).normal(0,.04,n);x=np.zeros((n,D));y=np.zeros(n);lag=np.zeros(33);z=0.;yp=0.;f=np.zeros(6)
    for t in range(n):
        lag[1:]=lag[:-1];lag[0]=u[t];f=ALPHAS*f+u[t];z=alpha*z+.25*u[t]
        sharp=world=="sharp" or (world=="switch" and t<n//2)
        x[t]=np.r_[1.,yp,lag,lag**3,f]
        yp=.6*yp+(.85*np.tanh(1.8*lag[d]) if sharp else z)+noise[t];y[t]=yp
    return x,y,u,d,alpha
def fit(x,y,ids):
    ids=np.array(ids,int);a=x[:,ids];scale=np.maximum(np.sqrt(np.mean(a*a,axis=0)),.01);scale[0]=1
    b=a/scale;reg=np.eye(len(ids))*.05;reg[0,0]=1e-8
    w=np.linalg.solve(b.T@b+reg,b.T@y)/scale
    return w
def propose(x,y,ids,prune):
    ids=list(ids);w=fit(x,y,ids);a=x[:,ids];res=y-a@w
    free=np.array([i for i in range(2,D) if i not in ids],int)
    options=[ids]
    if len(free):
        q=x[:,free];q=q-a@np.linalg.lstsq(a,q,rcond=1e-8)[0]
        score=np.abs(q.T@res)/np.maximum(np.linalg.norm(q,axis=0),1e-9)
        add=int(free[score.argmax()]);options.append(sorted(ids+[add]))
    if prune and len(ids)>3:
        removable=np.arange(2,len(ids));drop=ids[int(removable[np.argmin(abs(w[removable])*np.sqrt(np.mean(a[:,removable]**2,axis=0)))])]
        reduced=[i for i in ids if i!=drop];options.append(reduced)
        if len(free):options.append(sorted(reduced+[add]))
    return options
def score(y,p,k):
    n=len(y);return .5*n*np.log(np.mean((y-p)**2)+1e-8)+.5*k*np.log(n)+k*np.log(D)
def run(s,world,arm):
    x,y,u,d,alpha=plant(s,world,T,10);ids=list(range(D)) if arm=="dense" else [0,1,2]
    pred=np.zeros(T);masks=np.zeros((T//B,D),bool);events=[];proposals=[]
    for j,t in enumerate(range(0,T,B)):
        masks[j,ids]=True;stop=t+B
        if t==0:continue
        xx=x[max(0,t-WIN):t];yy=y[max(0,t-WIN):t]
        opts=propose(xx,yy,ids,arm=="grow_prune") if arm in ("grow","grow_prune") else [ids]
        vals=[];ps=[]
        for cand in opts:
            w=fit(xx,yy,cand);p=x[t:stop,cand]@w;ps.append(p);vals.append(score(y[t:stop],p,len(cand)-2))
            proposals.append(dict(t=t,ids=cand,score=float(vals[-1]),mse=float(np.mean((y[t:stop]-p)**2))))
        pred[t:stop]=ps[0];winner=int(np.argmin(vals));new=opts[winner]
        if winner:events.append(dict(t=stop,old=ids,new=new,delta=float(vals[winner]-vals[0])))
        ids=new
    w=fit(x[-WIN:],y[-WIN:],ids)
    xx,yy,uu,_,_=plant(s,"smooth" if world=="switch" else world,400,100)
    p=xx[:,ids]@w;roll=p.copy();yp=yy[63]
    for t in range(64,len(yy)):
        f=xx[t,ids].copy();f[ids.index(1)]=yp;yp=float(f@w);roll[t]=yp
        if not np.isfinite(yp) or abs(yp)>1e6:roll[t:]=np.clip(yp,-1e6,1e6);break
    counts=masks.sum(1);metrics=dict(online=float(np.mean((pred[B:]-y[B:])**2)),pre=float(np.mean((pred[640:960]-y[640:960])**2)),late=float(np.mean((pred[-320:]-y[-320:])**2)),held=float(np.mean((p[64:]-yy[64:])**2)),roll=float(np.mean((roll[64:]-yy[64:])**2)),size=len(ids),changes=len(events),adds=sum(len(set(e["new"])-set(e["old"])) for e in events),drops=sum(len(set(e["old"])-set(e["new"])) for e in events),lag_hit=int(2+d in ids or 35+d in ids),filters=sum(i>=68 for i in ids))
    return dict(x=x,y=y,u=u,pred=pred,masks=masks,ids=np.array(ids),weights=w,test_x=xx,test_y=yy,test_u=uu,test_pred=p,test_roll=roll,delay=d,alpha=alpha,events=np.array(json.dumps(events)),proposals=np.array(json.dumps(proposals))),metrics
def job(s,world,out):
    rows=[]
    for arm in ARMS:
        a,m=run(s,world,arm);f=pathlib.Path(out)/f"{arm}_{world}_s{s}.npz";np.savez_compressed(f,**a)
        rows.append(dict(seed=s,world=world,arm=arm,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),**m))
    return rows
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",type=pathlib.Path,required=True);a=p.parse_args();a.out.mkdir(exist_ok=True)
    assert not list(a.out.glob("*.npz"));root=pathlib.Path(__file__).resolve().parents[1];start=time.time()
    commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip();rows=[]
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
