"""9C nonlinear interfaces on frozen empirical operators."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time
import state_realization_9c as era
SEEDS=range(370,382);WORLDS=("square","product","switch");ARMS=("linear","quadratic","module_mlp","lag_mlp");CUTS=(80,200,500,800)
def rng(s,k):return np.random.default_rng(np.random.SeedSequence([s,k]))
def plant(s,w,n,tag,train=False,amp=.8):
    r=rng(s,1);a=r.uniform(.75,.90);rho=r.uniform(.8,.92);om=r.uniform(.18,.45);rot=rho*np.array([[np.cos(om),-np.sin(om)],[np.sin(om),np.cos(om)]])
    g=rng(s,tag);u=g.uniform(-amp,amp,n);hold=np.repeat(g.uniform(-amp,amp,(n+7)//8),8)[:n];u=np.where((np.arange(n)//40)%2==0,u,hold)
    v=0.;z=np.zeros(2);c=np.empty((n,2))
    for t,q in enumerate(u):
        v=a*v+.25*q;z=rot@z+np.array([.25*q,0.]);c[t]=[v,z[0]]
    A,B=c.T
    clean={"square":A+.8*B**2,"product":A*B,"switch":np.where(B>0,A,-A)}[w]
    if train:clean=np.r_[A[:800],B[800:1600],clean[1600:]]
    return u,clean+rng(s,tag+1).normal(0,.04,n),c,np.array([a,rho,om])
def calibrate(u,y,t):
    X=era.design(u);b,h=era.fir_fit(X[t-720:t-80],y[t-720:t-80]);ms,_=era.realization(h,b)
    def score(m):
        p=era.predict(m,u[:t])[-80:];return 40*np.log(np.mean((p-y[t-80:t])**2)+1e-10)+.5*era.count(len(m["B"]))*np.log(80)
    return min((m for k,m in ms.items() if k in (1,2,3,4,6,8)),key=score)
def pack(m):return {k:v.tolist() if isinstance(v,np.ndarray) else v for k,v in m.items()}
def sensors(lib,u):return np.column_stack([era.predict(m,u) for m in lib])
def lags(u):return np.lib.stride_tricks.sliding_window_view(np.r_[np.zeros(23),u],24)[:,::-1].copy()
def features(x,arm):
    if arm=="quadratic":
        a,b=x.T;return np.column_stack((a,b,a*a,a*b,b*b))
    return x
def fit(x,y,arm,s):
    x=features(x,arm);mu=x.mean(0);sd=np.maximum(x.std(0),.01);q=(x-mu)/sd
    if arm in ("linear","quadratic"):
        f=np.column_stack((np.ones(len(q)),q));reg=.02*np.eye(f.shape[1]);reg[0,0]=1e-8
        w=np.linalg.solve(f.T@f+reg,f.T@y)
        return dict(mu=mu,sd=sd,w=w)
    r=rng(s,90);d=q.shape[1];H=12
    W=r.normal(0,.4/np.sqrt(d),(d,H));b=np.zeros(H);v=r.normal(0,.1,H);skip=np.zeros(d);bias=np.array([y.mean()])
    ps=[W,b,v,skip,bias];m=[np.zeros_like(p) for p in ps];vv=[np.zeros_like(p) for p in ps]
    for t in range(1,221):
        h=np.tanh(q@W+b);err=(h@v+q@skip+bias-y)/len(y);dz=(err[:,None]*v)*(1-h*h)
        gs=[q.T@dz,dz.sum(0),h.T@err,q.T@err,np.array([err.sum()])]
        for i,(p,g) in enumerate(zip(ps,gs)):
            m[i]=.9*m[i]+.1*g;vv[i]=.999*vv[i]+.001*g*g
            p-=.015*(m[i]/(1-.9**t))/(np.sqrt(vv[i]/(1-.999**t))+1e-8)
    return dict(mu=mu,sd=sd,W=W,b=b,v=v,skip=skip,bias=bias)
def predict(m,x,arm):
    q=(features(x,arm)-m["mu"])/m["sd"]
    if "w" in m:return m["w"][0]+q@m["w"][1:]
    return np.tanh(q@m["W"]+m["b"])@m["v"]+q@m["skip"]+m["bias"]
def run(s,w):
    u,y,c,truth=plant(s,w,2400,10,True);lib=[calibrate(u,y,t) for t in (800,1600)]
    tx=sensors(lib,u)[1600:];ly=lags(u)[1600:];tests=[plant(s,w,480,100+j*2,amp=a) for j,a in enumerate((.8,1.1))]
    sx=[sensors(lib,t[0]) for t in tests];lx=[lags(t[0]) for t in tests];labels=np.array([t[1] for t in tests]);res={}
    for arm in ARMS:
        x=ly if arm=="lag_mlp" else tx;test=lx if arm=="lag_mlp" else sx
        preds=[];metrics=[];models=[];ab=[]
        for n in CUTS:
            m=fit(x[:n],y[1600:1600+n],arm,s);p=np.array([predict(m,q,arm) for q in test]);preds.append(p);metrics.append(np.mean((p[:,160:]-labels[:,160:])**2,axis=1));models.append(pack(m))
            if arm!="lag_mlp":
                aa=[]
                for j in range(2):
                    q=test[0].copy();q[:,j]=x[:n,j].mean();aa.append(float(np.mean((predict(m,q,arm)[160:]-labels[0,160:])**2)))
                ab.append(aa)
        res[arm]=(dict(u=u,y=y,components=c,truth=truth,library=np.array(json.dumps([pack(m) for m in lib])),models=np.array(json.dumps(models)),test_u=np.array([t[0] for t in tests]),test_y=labels,test_pred=np.array(preds),scores=np.array(metrics),ablation=np.array(ab)),dict(scores=np.array(metrics).tolist(),ablation=ab,rank=[len(m["B"]) for m in lib],params=sum(v.size for k,v in m.items() if k not in ("mu","sd"))))
    return res
def job(s,w,out):
    rows=[]
    for arm,(a,m) in run(s,w).items():
        f=pathlib.Path(out)/f"{arm}_{w}_s{s}.npz";np.savez_compressed(f,**a);rows.append(dict(seed=s,world=w,arm=arm,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),**m))
    return rows
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",required=True,type=pathlib.Path);a=p.parse_args();a.out.mkdir(exist_ok=True);assert not list(a.out.glob("*.npz"))
    root=pathlib.Path(__file__).resolve().parents[1];start=time.time();commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip();rows=[]
    with cf.ProcessPoolExecutor(max_workers=10) as ex:
        fs={ex.submit(job,s,w,str(a.out)):(s,w) for s in SEEDS for w in WORLDS}
        for f in cf.as_completed(fs):rows+=f.result();print(len(rows),"/144",fs[f],flush=True)
    out={}
    for w in WORLDS:
        out[w]={}
        for arm in ARMS:
            q=[r for r in rows if r["world"]==w and r["arm"]==arm];assert len(q)==12
            out[w][arm]=dict(scores=np.mean([r["scores"] for r in q],axis=0).tolist(),ablation=np.mean([r["ablation"] for r in q],axis=0).tolist() if arm!="lag_mlp" else [],params=q[0]["params"],rank=np.mean([r["rank"] for r in q],axis=0).tolist())
    result=dict(commit=commit,seconds=time.time()-start,rows=rows,arms=out);(a.out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False));print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2),flush=True)
if __name__=="__main__":main()
