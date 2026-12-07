"""9A-LATENT-A: causal observer comparison, no controller takeover."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import argparse,concurrent.futures as cf,hashlib,json,pathlib,subprocess,time
import numpy as np
import closed_loop_9a0 as base
import recursive_iv_9a_mem as mem
N=8000; SEEDS=tuple(range(60,80)); NAMES=("raw","short_c","known_kf","adaptive_kf","learned_rnn","fixed_rnn","reset_rnn")
K=len(NAMES); H=8; D=4; P=H*(H+D)
class KF:
    def __init__(self,known,b):
        self.known=known;self.b=b if known else 0.;self.a=.92 if known else 0.
        self.rho=np.array([.55,.985] if known else [.9]);self.var=np.array([.08**2,.10**2] if known else [.01])
        self.x=np.zeros(1+len(self.rho));self.P=np.diag(np.r_[0.,self.var])
        self.R=.05**2;self.last=np.zeros(2);self.mean=0.;self.ac=np.zeros(2);self.count=0;self.clip=0
    def receive(self,o,raw_res,theta):
        e=o-self.x[0];s=self.P[0,0]+self.R;g=self.P[:,0]/s
        self.x+=g*e;I=np.eye(len(g));I[:,0]-=g
        self.P=I@self.P@I.T+self.R*np.outer(g,g);self.P=(self.P+self.P.T)/2
        assert np.isfinite(self.x).all() and s>0
        if not self.known:
            aa,bb=np.clip(theta[:2],[-1.2,-1.],[1.2,1.]);self.clip+=int(aa!=theta[0] or bb!=theta[1]);self.a,self.b=aa,bb
            if raw_res is not None:
                self.count+=1;v=raw_res-self.mean;self.mean+=.005*v
                self.ac=.995*self.ac+.005*v*self.last;self.last=np.array([v,self.last[0]])
                if self.count>=200 and self.ac[0]>1e-8:
                    self.rho[0]=np.clip(self.ac[1]/self.ac[0],.05,.995)
                    self.var[0]=np.clip(self.ac[0]/self.rho[0],1e-5,1.)
        d=float(self.x[1:].sum());offset=d+self.a*(self.x[0]-o)
        # adaptive filter uses bounded plant internally; align offset to common raw prediction
        if not self.known:offset+=(self.a-theta[0])*o
        return offset,d,e*e/s
    def advance(self,u):
        F=np.diag(np.r_[self.a,self.rho]);F[0,1:]=1.
        Q=np.diag(np.r_[0.,self.var*(1-self.rho**2)])
        self.x=F@self.x;self.x[0]+=self.b*u;self.P=F@self.P@F.T+Q
class RNN:
    def __init__(self,seed,mode):
        r=base.rng(seed,811);self.W=r.normal(size=(H,H));self.W*=.5/np.linalg.norm(self.W,2)
        self.V=r.normal(0,.2,(H,D));self.w=np.zeros(H);self.alpha=np.geomspace(.02,.5,H)
        self.h=np.zeros(H);self.S=np.zeros((H,P));self.grad=None;self.mode=mode
    def advance(self,f):
        if self.mode=="reset":self.h.fill(0);self.S.fill(0)
        old=self.h.copy();v=np.tanh(self.W@old+self.V@f);j=self.alpha*(1-v*v)
        if self.mode!="fixed":
            self.S=(np.diag(1-self.alpha)+j[:,None]*self.W)@self.S
            idx=np.arange(H);self.S[:,:H*H].reshape(H,H,H)[idx,idx,:]+=j[:,None]*old
            self.S[:,H*H:].reshape(H,H,D)[idx,idx,:]+=j[:,None]*f
        self.h=(1-self.alpha)*old+self.alpha*v
        self.grad=np.r_[self.w@self.S,self.h] if self.mode!="fixed" else np.r_[np.zeros(P),self.h]
        return float(self.w@self.h)
    def learn(self,e):
        if self.grad is None:return
        g=self.grad;delta=.02*e*g/max(1.,float(g@g))
        self.W+=delta[:H*H].reshape(H,H);self.V+=delta[H*H:P].reshape(H,D);self.w+=delta[P:]
        assert np.isfinite(self.W).all() and np.isfinite(self.V).all() and np.isfinite(self.w).all()
class Observer:
    def __init__(self,seed,b):
        self.zz=np.zeros((8,8));self.zx=np.zeros((8,3));self.zy=np.zeros((8,K));self.zc=np.zeros((8,K));self.mass=0
        self.cx=np.zeros(3);self.cy=0.;self.theta=np.zeros((K,3));self.valid=np.zeros(K,bool)
        self.ring=np.zeros(7);self.pending=None;self.o=0.;self.u_prev=0.
        self.known=KF(True,b);self.adapt=KF(False,0.);self.rnns=[RNN(seed,m) for m in ("learned","fixed","reset")]
        self.pred=None;self.offset=None;self.latent=None;self.nis=None;self.rawres=0.
    def receive(self,o,t):
        rawres=None
        if self.pred is not None:
            err=o-self.pred;rawres=float(err[0]+self.offset[0])
            for r,e in zip(self.rnns,err[4:]):r.learn(float(e))
            phi,iv=self.pending;self.cx=.995*self.cx+phi;self.cy=.995*self.cy+o
            if iv is not None:
                corr=self.offset.copy();corr[0]=0
                self.zz+=np.outer(iv,iv);self.zx+=np.outer(iv,phi);self.zy+=np.outer(iv,o-corr);self.zc+=np.outer(iv,corr);self.mass+=1
        if t>=200 and t%20==0:self.solve()
        th=self.theta[0];short=(self.cy-th[:2]@self.cx[:2])/self.cx[2] if self.cx[2]>0 else 0.
        ko,kd,kn=self.known.receive(o,rawres,th);ao,ad,an=self.adapt.receive(o,rawres,th)
        f=np.array([o,self.u_prev,rawres if rawres is not None else 0.,1.])
        nn=[r.advance(f) for r in self.rnns]
        self.offset=np.array([th[2],short,ko,ao,*nn])
        self.latent=np.array([th[2],short,kd,ad,*nn])
        self.nis=np.array([kn,an]);self.o=o
    def solve(self):
        self.valid[:]=False
        C=np.linalg.cholesky(self.zz/self.mass);F=np.linalg.solve(C,self.zx/self.mass);V=np.linalg.solve(C,self.zy/self.mass)
        th,_,rank,_=np.linalg.lstsq(F,V,rcond=None)
        if rank==3 and np.isfinite(th).all():self.theta=th.T.copy();self.valid[:]=True
    def execute(self,u,eta,t):
        th=self.theta[0];self.pred=th[0]*self.o+th[1]*u+self.offset
        self.pred[2]=self.known.a*self.o+self.known.b*u+self.offset[2]
        # adaptive KF prediction equals actual bounded-filter prediction even if b clipped.
        self.pred[3]+=(self.adapt.b-th[1])*u
        # adaptive correction for IV must exclude current action-dependent term (avoid mechanical b subtraction).
        self.known.advance(u);self.adapt.advance(u)
        self.ring[1:]=self.ring[:-1];self.ring[0]=eta
        self.pending=(np.array([self.o,u,1.]),np.r_[self.ring,1.] if t>=6 else None);self.u_prev=u
        return self.pred.copy()
def replay(z,s,n=None):
    n=len(z["u"]) if n is None else n;ob=Observer(s,base.gain(s));pred=np.empty((n,K));off=np.empty_like(pred);latent=np.empty_like(pred);nis=np.empty((n,2))
    theta=[];valid=[];cross=[];ticks=[]
    for t in range(n+1):
        ob.receive(z["o"][t],t)
        if t>=200 and t%20==0:
            theta.append(ob.theta.copy());valid.append(ob.valid.copy());cross.append(ob.zc.copy()/ob.mass);ticks.append(t)
        if t==n:break
        off[t]=ob.offset;latent[t]=ob.latent;nis[t]=ob.nis;pred[t]=ob.execute(z["u"][t],z["eta"][t],t)
    return dict(pred=pred,offset=off,latent=latent,nis=nis,theta=np.array(theta),valid=np.array(valid),cross=np.array(cross),ticks=np.array(ticks),filter_clip=np.array(ob.adapt.clip))
def corr(x,y):
    if np.std(x)<1e-12 or np.std(y)<1e-12:return 0.
    return float(np.corrcoef(x,y)[0,1])
def evaluate(z,r,s):
    b=base.gain(s);e=z["o"][1:,None]-r["pred"];sl=slice(4000,None);d=z["disturbance"].sum(1)
    th=r["theta"];valid=r["valid"];aerr=np.abs(th[:,:,0]-.92);berr=np.abs(th[:,:,1]-b)/.4;sign=np.sign(th[:,:,1])==np.sign(b);good=valid&sign&(aerr<=.1)&(berr<=.15)
    out={}
    for k,name in enumerate(NAMES):
        v=e[sl,k];p=r["offset"][6:,k];lag=np.column_stack([z["eta"][6-j:len(z["u"])-j] for j in range(7)])
        hits=np.flatnonzero(r["ticks"]>=4000);lock=None
        for j in range(4,len(hits)):
            if good[hits[j-4:j+1],k].all():lock=hits[j];break
        q=dict(mse=float(np.mean(v*v)),lag1=corr(v[1:],v[:-1]),lag10=corr(v[10:],v[:-10]),theta=th[-1,k].tolist(),rank=bool(valid[-1,k]),sign=bool(sign[-1,k]),joint=bool(good[-1,k]),a_abs=float(aerr[-1,k]),b_rel=float(berr[-1,k]),offset_corr_max=max(abs(corr(p,lag[:,j])) for j in range(7)),latent_corr=corr(r["latent"][sl,k],d[sl]),latent_rmse=float(np.sqrt(np.mean((r["latent"][sl,k]-d[sl])**2))),locked=lock is not None,postlock_bad=float(np.mean(~good[lock:,k])) if lock is not None else None)
        if name in ("known_kf","adaptive_kf"):q["nis"]=float(np.mean(r["nis"][sl,k-2]))
        out[name]=q
    return out
def job(s,out):
    z=mem.behavior(s,"static");r=replay(z,s);assert np.allclose(r["theta"][-1,0],mem.batch(z,N,6,0),atol=1e-8)
    assert np.isfinite(r["pred"]).all() and r["valid"].all()
    p=pathlib.Path(out)/f"seed_{s}.npz";np.savez_compressed(p,**z,**r)
    q=dict(seed=s,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),filter_clip=int(r["filter_clip"]),arms=evaluate(z,r,s))
    p.with_suffix(".json").write_text(json.dumps(q,indent=2,allow_nan=False));return q
def summarize(rows):
    out={}
    for name in NAMES:
        qs=[q["arms"][name] for q in rows]
        v=dict(sign=sum(q["sign"] for q in qs),joint=sum(q["joint"] for q in qs),rank=sum(q["rank"] for q in qs),locked=sum(q["locked"] for q in qs))
        for m in ("mse","a_abs","b_rel","offset_corr_max","latent_corr","latent_rmse"):v[m]=float(np.mean([q[m] for q in qs]))
        for m in ("lag1","lag10"):v[m]=float(np.mean([abs(q[m]) for q in qs]))
        xs=[q["postlock_bad"] for q in qs if q["locked"]];v["postlock_bad"]=float(np.mean(xs)) if xs else None
        if name in ("known_kf","adaptive_kf"):v["nis"]=float(np.mean([q["nis"] for q in qs]))
        out[name]=v
    r=out["learned_rnn"];g=dict(sign=r["sign"]==20,joint=r["joint"]>=18,mse_baseline=r["mse"]<=.8*out["short_c"]["mse"],mse_reference=r["mse"]<=1.25*out["known_kf"]["mse"],whitening=r["lag1"]<=.1 and r["lag10"]<=.1)
    return dict(primary_pass=all(g.values()),gates=g,arms=out,rows=rows)
def selftest():
    rr=base.rng(999,111);f=rr.normal(size=(10,D));r=RNN(999,"learned");r.w=rr.normal(0,.2,H)
    def calc(j=None,delta=0):
        q=RNN(999,"learned");q.w=r.w.copy()
        if j is not None:
            if j<H*H:q.W.ravel()[j]+=delta
            elif j<P:q.V.ravel()[j-H*H]+=delta
            else:q.w[j-P]+=delta
        for x in f:y=q.advance(x)
        return y,q.grad
    _,g=calc()
    for j in (0,10,H*H-1,H*H,P-1,P,P+H-1):
        assert abs((calc(j,1e-6)[0]-calc(j,-1e-6)[0])/2e-6-g[j])<1e-7
    z=mem.behavior(999,"static",240);r=replay(z,999);q=replay(z,999,220)
    assert np.array_equal(r["pred"][:220],q["pred"]) and np.allclose(q["theta"][-1,0],mem.batch(z,220,6,0),atol=1e-8)
    k=KF(True,-.4)
    for t in range(100):k.receive(0.,None,np.zeros(3));k.advance(0.);assert np.linalg.eigvalsh(k.P).min()>=-1e-12
    print("PASS RTRL finite differences, prefix causality, raw IV batch parity, KF covariance",flush=True)
def main():
    p=argparse.ArgumentParser();p.add_argument("--selftest",action="store_true");p.add_argument("--out",type=pathlib.Path);a=p.parse_args();selftest()
    if a.selftest:return
    if a.out is None:p.error("--out required")
    a.out.mkdir(parents=True,exist_ok=True)
    if list(a.out.glob("*.npz")) or (a.out/"status.json").exists():raise RuntimeError("fresh output required")
    root=pathlib.Path(__file__).resolve().parents[1];start=time.time()
    state=dict(commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip(),source_hashes={n:hashlib.sha256((root/n).read_bytes()).hexdigest() for n in ("primitives/closed_loop_9a0.py","primitives/recursive_iv_9a_mem.py","primitives/latent_9a.py","primitives/ROUND9A_LATENT_PREREG.md")},phase="running",total=20,completed=0,failed=0)
    def save():
        p=a.out/"status.tmp";p.write_text(json.dumps(state,indent=2));p.replace(a.out/"status.json")
    save();rows=[]
    with cf.ProcessPoolExecutor(max_workers=10) as ex:
        fs={ex.submit(job,s,str(a.out)):s for s in SEEDS}
        for f in cf.as_completed(fs):
            try:
                q=f.result();rows.append(q);state["completed"]+=1;print(f'{state["completed"]}/20 s{q["seed"]} rnn MSE={q["arms"]["learned_rnn"]["mse"]:.5f}',flush=True)
            except Exception as e:state["failed"]+=1;print("FAILED",fs[f],repr(e),flush=True)
            save()
    state["seconds"]=time.time()-start
    if state["failed"]:state["phase"]="failed";save();raise SystemExit(1)
    rows.sort(key=lambda q:q["seed"]);q=summarize(rows);(a.out/"summary.json").write_text(json.dumps(q,indent=2,allow_nan=False));state.update(phase="finished",primary_pass=q["primary_pass"]);save();print(json.dumps({k:v for k,v in q.items() if k!="rows"},indent=2),flush=True)
if __name__=="__main__":main()
