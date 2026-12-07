"""9B adaptive-duration macro intervention pilot."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time
import homeostat_9b as h
import closed_loop_9a0 as base
N=2000; SEEDS=range(270,286); TAUS=(75,300); Q=64; D=78
ARMS=("fixed10","fixed20","fixed40","random_duration","adaptive")
A=np.array([0.,-.65,.65,-.325,.325]); H=np.repeat([10,20,40],5); AMP=np.tile(A,3)
COLS="x v E R0 R1 u next_x next_v next_E next_R0 next_R1 intake motor spill deficit choice duration obs_v obs_E obs_c obs_g".split()
def gate(e):return 1/(1+np.exp(-5*np.tanh(3*(h.ESET-e)/h.ESET-.25)))
def feat(o,a,d):
    v,e,c,g=np.moveaxis(o,-1,0);v=np.clip(v*4,-1,1);e=np.clip((h.ESET-e)/h.ESET,-1,1);c=np.clip(c,0,1.5);g=np.clip(g,-1.5,1.5)
    f=np.stack([np.ones_like(v),v,e,c,g,v*v,e*e,c*c,g*g,v*g,c*e,v*e,c*g],axis=-1)
    aa=np.broadcast_to(a,v.shape)[...,None]/.65
    f=np.concatenate([f,aa*f,aa*aa*f],axis=-1)/np.sqrt(13)
    return np.concatenate([f,np.broadcast_to(np.log2(np.asarray(d)/20),v.shape)[...,None]*f],axis=-1)
def obs(x,v,e,r,p,eps):
    c,g=h.field(x,p,r);return np.array([v,e,c,g])+eps
def queries(s,tau,w,b):
    r=base.rng(s,3040).random((Q,7));x0=r[:,0]*8;v0=(r[:,1]-.5)*.3;e0=.35+1.6*r[:,2];r0=.1+.9*r[:,3:5];phase=r[:,5]*2*np.pi;t0=np.floor(r[:,6]*1500)
    def p(t):return (np.array([0.,4.])+.35*np.sin(2*np.pi*(t0+t)[:,None]/700+phase[:,None]))%8
    eps=base.rng(s,3041).normal(size=(41,Q,4))*[.006,.015,.01,.015]
    o=obs(x0,v0,e0,r0,p(0),eps[0].T).T
    F=feat(np.broadcast_to(o[:,None,:],(Q,15,4)),AMP,H);pred=F@w
    x=np.repeat(x0[:,None],15,axis=1);v=np.repeat(v0[:,None],15,axis=1);e=np.repeat(e0[:,None],15,axis=1);stock=np.broadcast_to(r0[:,None,:],(Q,15,2)).copy();alive=np.ones((Q,15),bool);regen=1-np.exp(-1/tau)
    for t in range(40):
        valid=alive&(t<H);u=gate(e+eps[t,:,None,1])*AMP
        x1,v1,e1,r1,*_=h.transition(x,v,e,stock,u,b,p(t+1)[:,None,:],regen)
        x=np.where(valid,x1,x);v=np.where(valid,v1,v);e=np.where(valid,e1,e);stock=np.where(valid[...,None],r1,stock);alive&=e>0
    true=(e-e0[:,None])*20/H
    def metric(p,t):return float(np.mean((p-t)**2)),float(np.mean(t.max(1)-np.take_along_axis(t,p.argmax(1)[:,None],axis=1)[:,0]))
    return o,pred,true,metric(pred[:,5:10],true[:,5:10]),metric(pred,true)
def run(s,tau,arm):
    _,p,eps,_=h.exogenous(s,N);r=base.rng(s,3014);x=(p[0,0]+r.choice([2.,6.])+r.uniform(-.15,.15))%8
    v=0.;e=h.ESET;stock=np.ones(2);b=.075 if s%2==0 else -.075;regen=1-np.exp(-1/tau)
    rng=base.rng(s,3013);jitter=rng.random((N,15));duration=rng.integers(0,3,size=N)
    P=np.eye(D)*4;w=np.zeros(D);rows=[];blocks=[];end=0;updates=0
    for t in range(N):
        o=obs(x,v,e,stock,p[t],eps[t])
        if t==end:
            F=feat(np.broadcast_to(o,(15,4)),AMP,H);m=F@w;var=np.sum((F@P)*F,axis=1);score=m+.12*np.sqrt(np.maximum(var,0))+1e-9*jitter[t]
            if arm=="adaptive":ids=np.arange(15)
            else:
                k={"fixed10":0,"fixed20":1,"fixed40":2}.get(arm,duration[t]);ids=np.arange(5*k,5*k+5)
            k=int(ids[np.argmax(score[ids])]);f=F[k];start=t;end=t+int(H[k]);startE=o[1];pm=m[k];pv=var[k]
        u=gate(o[1])*AMP[k];x1,v1,e1,r1,i,c,spill,deficit=h.transition(x,v,e,stock,u,b,p[t+1],regen)
        rows.append([x,v,e,*stock,u,x1,v1,e1,*r1,i,c,spill,deficit,k,H[k],*o])
        if t+1==end:
            target=(e1+eps[t+1,1]-startE)*20/H[k];pf=P@f;den=1+f@pf;w+=pf*(target-f@w)/den;P-=np.outer(pf,pf)/den;updates+=1
            blocks.append([start,H[k],k,pm,pv,target,np.trace(P)])
        x,v,e,stock=x1,v1,e1,r1
        if e<=0:break
    tr=np.array(rows);bl=np.array(blocks).reshape(-1,7);assert np.isfinite(tr).all() and np.allclose(tr[:,8]-tr[:,2],tr[:,11]-h.BASAL-tr[:,12]-tr[:,13]+tr[:,14])
    o,pr,truth,m20,mall=queries(s,tau,w,b);n=len(tr)
    out=dict(steps=n,survived=bool(n==N and e>0),final=float(e),motor=float(tr[:,12].sum()),intake=float(tr[:,11].sum()),updates=updates,mse20=m20[0],regret20=m20[1],mseall=mall[0],regretall=mall[1],mean_duration=float(tr[:,16].mean()),early_duration=float(tr[:min(n,300),16].mean()),late_duration=float(tr[-min(n,300):,16].mean()),frac10=float(np.mean(tr[:,16]==10)),frac20=float(np.mean(tr[:,16]==20)),frac40=float(np.mean(tr[:,16]==40)))
    return tr,bl,w,P,o,pr,truth,out
def job(s,tau,out):
    rows=[]
    for arm in ARMS:
        tr,bl,w,P,o,pr,truth,m=run(s,tau,arm);f=pathlib.Path(out)/f"{arm}_s{s}_tau{tau}.npz"
        np.savez_compressed(f,trace=tr,blocks=bl,weights=w,cov=P,query_obs=o,pred=pr,true=truth,columns=np.array(COLS))
        rows.append(dict(seed=s,tau=tau,arm=arm,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),**m))
    return rows
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",type=pathlib.Path,required=True);a=p.parse_args();a.out.mkdir(exist_ok=True)
    assert not list(a.out.glob("*.npz"));root=pathlib.Path(__file__).resolve().parents[1];start=time.time();commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip();rows=[]
    with cf.ProcessPoolExecutor(max_workers=10) as ex:
        fs={ex.submit(job,s,t,str(a.out)):(s,t) for s in SEEDS for t in TAUS}
        for f in cf.as_completed(fs):
            rows+=f.result();print(len(rows),"/160",fs[f],flush=True)
    out={}
    for t in TAUS:
        out[str(t)]={}
        for arm in ARMS:
            q=[r for r in rows if r["tau"]==t and r["arm"]==arm];assert len(q)==16
            d={k:float(np.mean([r[k] for r in q])) for k in q[0] if k not in ("seed","tau","arm","sha256","survived")};d["survived"]=sum(r["survived"] for r in q);out[str(t)][arm]=d
    result=dict(commit=commit,seconds=time.time()-start,transitions=sum(q["steps"] for q in rows),rows=rows,arms=out)
    (a.out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False));print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2),flush=True)
if __name__=="__main__":main()
