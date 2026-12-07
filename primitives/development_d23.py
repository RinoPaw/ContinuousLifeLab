"""D23: learn continuous state-dependent decay with frozen empirical temporal bases."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time
import nonlinear_interface_9c as ni
SEEDS=range(562,574);WORLDS=("leaky_product","modulated","gated_hold");ARMS=("linear","quadratic","constant","modulated")
CAL=1600;TRAIN=4800;PROBE=800;WARM=160
def rng(s,k):return np.random.default_rng(np.random.SeedSequence([s,k]))
def sigmoid(x):return 1/(1+np.exp(-np.clip(x,-35,35)))
def plant(s,w,n,tag,amp=.8,train=False):
    r=rng(s,1);a=r.uniform(.75,.90);rho=r.uniform(.8,.92);om=r.uniform(.18,.45);rot=rho*np.array([[np.cos(om),-np.sin(om)],[np.sin(om),np.cos(om)]])
    pole=r.uniform(.82,.95);b=r.uniform(1.,2.5);k=r.uniform(4.,9.)*r.choice([-1,1]);theta=r.uniform(-.18,.18);kg=r.uniform(10,18)
    g=rng(s,tag);u=g.uniform(-amp,amp,n);hold=np.repeat(g.uniform(-amp,amp,(n+7)//8),8)[:n];u=np.where((np.arange(n)//40)%2==0,u,hold)
    A=0.;B=np.zeros(2);z=0.;out=np.empty((n,5))
    for t,v in enumerate(u):
        A=a*A+.25*v;B=rot@B+np.array([.25*v,0.])
        if w=="leaky_product":dec=pole;q=2*A*v
        elif w=="modulated":dec=.995*sigmoid(b+k*B[0]);q=1.3*v
        else:dec=.995*sigmoid(-kg*(B[0]-theta));q=v
        z=dec*z+(1-dec)*q;out[t]=[A,B[0],z,dec,q]
    y=.3*out[:,0]+out[:,2]
    if train:y=np.r_[out[:800,0],out[800:1600,1],y[1600:]]
    return u,y+rng(s,tag+1).normal(0,.025,n),out,[a,rho,om,pole,b,k,theta,kg]
def inputs(lib,u,mu=None,sd=None):
    x=np.column_stack((ni.sensors(lib,u),u))
    if mu is None:mu=x[:CAL].mean(0);sd=np.maximum(x[:CAL].std(0),.05)
    x=(x-mu)/sd
    f=np.column_stack([np.ones(len(x)),x]+[x[:,i]*x[:,j] for i in range(3) for j in range(i,3)])
    return x,f,mu,sd
def init(arm):
    n=4 if arm=="linear" else 10
    if arm in ("constant","modulated"):
        p=np.zeros(n+10+(1 if arm=="constant" else 4));p[n+10]=1.38629436112;return p
    return np.zeros(n)
def step(p,arm,x,f,z,S=None,ablate=False):
    if arm in ("linear","quadratic"):
        phi=f[:len(p)];return float(p@phi),0.,phi,0.
    skip=p[:10];q=float(p[10:20]@f);g=np.r_[1.,x] if arm=="modulated" else np.ones(1)
    if ablate:g=g.copy();g[1:]=0.
    sig=sigmoid(p[20:]@g);a=.995*sig;new=a*z+(1-a)*q
    if S is None:return float(skip@f+new),new,None,float(a)
    S=a*S;S[10:20]+=(1-a)*f;S[20:]+=(z-q)*.995*sig*(1-sig)*g
    grad=S.copy();grad[:10]+=f
    return float(skip@f+new),new,(grad,S),float(a)
def fit(arm,x,f,y):
    p=init(arm);m=np.zeros_like(p);v=np.zeros_like(p);S=np.zeros_like(p);z=0.;pred=[];dec=[]
    for t,(a,b,c) in enumerate(zip(x,f,y),1):
        yp,z,g,d=step(p,arm,a,b,z,S);pred.append(yp);dec.append(d)
        if isinstance(g,tuple):g,S=g
        g=g*(yp-c);g*=min(1.,5/max(1e-12,np.linalg.norm(g)))
        m=.9*m+.1*g;v=.999*v+.001*g*g;p=np.clip(p-.005*(m/(1-.9**t))/(np.sqrt(v/(1-.999**t))+1e-8),-12,12)
    return p,np.array(pred),np.array(dec)
def predict(p,arm,x,f,ablate=False):
    z=0.;pred=[];dec=[]
    for a,b in zip(x,f):
        y,z,_,d=step(p,arm,a,b,z,None,ablate);pred.append(y);dec.append(d)
    return np.array(pred),np.array(dec)
def run(s,w):
    u,y,truth,pars=plant(s,w,CAL+TRAIN,10,train=True);lib=[ni.calibrate(u,y,t) for t in (800,1600)];x,f,mu,sd=inputs(lib,u)
    tests=[plant(s,w,PROBE,100+j*2,amp=a) for j,a in enumerate((.8,1.1))];tx=[inputs(lib,t[0],mu,sd)[:2] for t in tests];ty=np.array([t[1] for t in tests]);tt=np.array([t[2] for t in tests]);res={}
    for arm in ARMS:
        p,yp,dec=fit(arm,x[CAL:],f[CAL:],y[CAL:]);pr=[predict(p,arm,a,b) for a,b in tx];pred=np.array([q[0] for q in pr]);pd=np.array([q[1] for q in pr]);score=np.mean((pred[:,WARM:]-ty[:,WARM:])**2,axis=1)
        ab=np.array([predict(p,arm,a,b,True)[0] for a,b in tx]) if arm=="modulated" else pred.copy();abscore=np.mean((ab[:,WARM:]-ty[:,WARM:])**2,axis=1)
        m=dict(scores=score.tolist(),ablation=abscore.tolist(),online=float(np.mean((yp-y[CAL:])**2)),tail=float(np.mean((yp[-800:]-y[-800:])**2)),params=len(p),rank=[len(a["B"]) for a in lib],decay_std=float(pd[0,WARM:].std()),decay_mae=float(np.mean(np.abs(pd[0,WARM:]-tt[0,WARM:,3]))))
        res[arm]=(dict(u=u,y=y,truth=truth,plant_params=np.array(pars),library=np.array(json.dumps([ni.pack(m) for m in lib])),mu=mu,sd=sd,params=p,train_pred=yp,train_decay=dec,test_u=np.array([t[0] for t in tests]),test_y=ty,test_truth=tt,test_pred=pred,test_decay=pd,ablation=ab),m)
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
            out[w][arm]={k:np.mean([r[k] for r in q],axis=0).tolist() for k in ("scores","ablation","online","tail","params","rank","decay_std","decay_mae")}
    result=dict(commit=commit,seconds=time.time()-start,rows=rows,arms=out);(a.out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False));print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2),flush=True)
if __name__=="__main__":main()
