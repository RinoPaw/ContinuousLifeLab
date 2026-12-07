"""Constant-memory recursive external IV; independent shadow diagnostics."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import argparse,concurrent.futures as cf,hashlib,json,pathlib,subprocess,time
import numpy as np
import closed_loop_9a0 as base
N=8000; SWITCH=4000; LMAX=6; FIRST=200; STEP=20
SEEDS=tuple(range(40,60)); WORLDS=("static","pole","gain")
HS=(200,500,1000,2000,0); LS=(1,6)
LAM=np.array([1-1/h if h else 1. for h in HS])
KEYS=tuple(f"L{l}_H{h or 'inf'}" for l in LS for h in HS)
TICKS=np.arange(FIRST,N+1,STEP)
class RecursiveIV:
    def __init__(self):
        self.zz=np.zeros((5,8,8));self.zx=np.zeros((5,8,3));self.zy=np.zeros((5,8))
        self.mass=np.zeros(5);self.mass2=np.zeros(5);self.ring=np.zeros(7);self.n=0
        self.pending=None;self.short_x=np.zeros(3);self.short_y=0.
        self.theta=np.zeros((10,3));self.valid=np.zeros(10,bool);self.condition=np.full(10,np.nan)
        self.singular=np.full((10,3),np.nan);self.rank=np.zeros(10,int)
    def receive(self,y,t):
        # pending from previous action. No access to current action or future obs.
        if self.pending is not None:
            z,x=self.pending
            self.zz*=LAM[:,None,None];self.zz+=np.outer(z,z)
            self.zx*=LAM[:,None,None];self.zx+=np.outer(z,x)
            self.zy*=LAM[:,None];self.zy+=z*y
            self.mass=LAM*self.mass+1;self.mass2=LAM**2*self.mass2+1
            self.short_x=.995*self.short_x+x;self.short_y=.995*self.short_y+y
        if t>=FIRST and t%STEP==0:self.solve()
    def execute(self,o,u,eta):
        self.ring[1:]=self.ring[:-1];self.ring[0]=eta;self.n+=1
        self.pending=(np.r_[self.ring,1.],np.array([o,u,1.])) if self.n>=7 else None
    def solve(self):
        for li,l in enumerate(LS):
            ix=np.r_[np.arange(l+1),7]
            for j in range(5):
                k=li*5+j;self.valid[k]=False
                try:
                    Z=self.zz[j][np.ix_(ix,ix)]/self.mass[j]
                    X=self.zx[j][ix]/self.mass[j];Y=self.zy[j][ix]/self.mass[j]
                    C=np.linalg.cholesky((Z+Z.T)/2)
                    F=np.linalg.solve(C,X);v=np.linalg.solve(C,Y)
                    th,_,r,s=np.linalg.lstsq(F,v,rcond=None)
                    self.rank[k]=r;self.singular[k]=s
                    self.condition[k]=s[0]/s[-1] if s[-1]>0 else np.inf
                    if r==3 and np.isfinite(th).all():
                        self.theta[k]=th;self.valid[k]=True
                except np.linalg.LinAlgError:self.rank[k]=0;self.condition[k]=np.inf
    def predict(self,o,u):
        x=np.array([o,u,1.]);p=self.theta@x
        c=(self.short_y-self.theta[:,:2]@self.short_x[:2])/self.short_x[2] if self.short_x[2]>0 else self.theta[:,2]
        return np.stack((p,self.theta[:,:2]@x[:2]+c),axis=1)
def truth(seed,world,n):
    a=np.full(n,.92);b=np.full(n,base.gain(seed))
    if world=="pole":a[SWITCH:]=.65
    if world=="gain":b[SWITCH:]*=-1
    return a,b
def behavior(seed,world,n=N):
    d,eps,eta=base.streams(seed,"train",n);a,b=truth(seed,world,n)
    th,P,k=base.init(seed,"online_9a0");x=np.zeros(n+1);o=np.zeros(n+1);u=np.zeros(n);phi=None
    for t in range(n):
        o[t]=x[t]+eps[t]
        if phi is not None:th,P=base.rls(th,P,phi,o[t]-phi@th)
        _,g=base.actor_loss_grad(th,k,o[t]);k-=base.LR*g
        u[t]=np.clip(np.tanh(k@np.array([o[t],1.]))+eta[t],-1,1)
        phi=np.array([o[t],u[t],1.]);x[t+1]=a[t]*x[t]+b[t]*u[t]+d[:,t].sum()
        if not np.isfinite(x[t+1]) or not np.isfinite(th).all() or not np.isfinite(k).all():raise FloatingPointError((seed,world,t))
    o[n]=x[n]+eps[n]
    return dict(x=x,o=o,u=u,eta=eta,disturbance=d.T,a=a,b=b,obs_noise=eps)
def batch(z,end,l,h):
    i=np.arange(6,end);X=np.c_[z["o"][i],z["u"][i],np.ones(len(i))]
    Z=np.column_stack([z["eta"][i-j] for j in range(l+1)]+[np.ones(len(i))]);Y=z["o"][i+1]
    w=(1-1/h)**np.arange(len(i)-1,-1,-1) if h else np.ones(len(i))
    sw=np.sqrt(w);F=Z*sw[:,None];V=X*sw[:,None];v=Y*sw
    Q,_=np.linalg.qr(F,mode="reduced");return np.linalg.lstsq(Q.T@V,Q.T@v,rcond=None)[0]
def replay(z):
    n=len(z["u"]);ticks=np.arange(FIRST,n+1,STEP);e=RecursiveIV()
    err=np.empty((n,10,2));ths=[];valid=[];cond=[];sing=[];ranks=[];ess=[]
    for t in range(n):
        e.receive(z["o"][t],t)
        if t>=FIRST and t%STEP==0:
            ths.append(e.theta.copy());valid.append(e.valid.copy());cond.append(e.condition.copy());sing.append(e.singular.copy());ranks.append(e.rank.copy());ess.append((e.mass**2/e.mass2).copy())
        pred=e.predict(z["o"][t],z["u"][t]);err[t]=z["o"][t+1]-pred
        e.execute(z["o"][t],z["u"][t],z["eta"][t])
    e.receive(z["o"][n],n)
    if n>=FIRST and n%STEP==0:
        ths.append(e.theta.copy());valid.append(e.valid.copy());cond.append(e.condition.copy());sing.append(e.singular.copy());ranks.append(e.rank.copy());ess.append((e.mass**2/e.mass2).copy())
    return dict(ticks=ticks,theta=np.array(ths),valid=np.array(valid),condition=np.array(cond),singular=np.array(sing),rank=np.array(ranks),ess=np.array(ess),residual=err)
def evaluate(z,r,world):
    ticks=r["ticks"];truth=np.column_stack((z["a"][ticks-1],z["b"][ticks-1]));th=r["theta"]
    ae=np.abs(th[:,:,0]-truth[:,0,None]);be=np.abs(th[:,:,1]-truth[:,1,None])/.4
    sign=np.sign(th[:,:,1])==np.sign(truth[:,1,None]);good=r["valid"]&sign&(ae<=.10)&(be<=.15)
    out={}
    for k,key in enumerate(KEYS):
        def at(t):
            i=np.where(ticks==t)[0][0];return dict(theta=th[i,k].tolist(),valid=bool(r["valid"][i,k]),sign=bool(sign[i,k]),joint=bool(good[i,k]),a_abs=float(ae[i,k]),b_rel=float(be[i,k]),condition=float(r["condition"][i,k]) if np.isfinite(r["condition"][i,k]) else None,ess=float(r["ess"][i,k%5]))
        post=ticks>SWITCH;idx=np.flatnonzero(post);lat=None
        if world!="static":
            for j in range(4,len(idx)):
                if good[idx[j-4:j+1],k].all():lat=int(ticks[idx[j]]-SWITCH);break
        q=dict(pre=at(SWITCH),end=at(N),latency=lat,post_a_mae=float(ae[post,k].mean()),post_b_mre=float(be[post,k].mean()))
        for ph,sl in (("pre",slice(FIRST,SWITCH)),("post",slice(SWITCH,N))):
            for j,name in enumerate(("normal","short_c")):
                v=r["residual"][sl,k,j]
                q[ph+"_"+name]=dict(mse=float(np.mean(v*v)),lag1=float(np.corrcoef(v[1:],v[:-1])[0,1]),lag10=float(np.corrcoef(v[10:],v[:-10])[0,1]))
        out[key]=q
    return out
def job(s,world,out):
    z=behavior(s,world);r=replay(z)
    # batch equivalence at preregistered prefixes on every formal trajectory
    for t in (200,4000,8000):
        ix=np.where(r["ticks"]==t)[0][0]
        for k,(l,h) in enumerate((l,h) for l in LS for h in HS):
            if r["valid"][ix,k]:assert np.allclose(r["theta"][ix,k],batch(z,t,l,h),rtol=1e-7,atol=1e-8),(s,world,t,k)
    p=pathlib.Path(out)/f"{world}_s{s}.npz";np.savez_compressed(p,**z,**r)
    q=dict(seed=s,world=world,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),arms=evaluate(z,r,world),
        behavior_post_cost=float(np.mean(.5*(z["x"][SWITCH+1:]**2+.05*z["u"][SWITCH:]**2))))
    p.with_suffix(".json").write_text(json.dumps(q,indent=2,allow_nan=False))
    return q
def summarize(rows):
    result={}
    for world in WORLDS:
        qs=[q for q in rows if q["world"]==world];assert len(qs)==20
        result[world]={}
        for key in KEYS:
            v=[q["arms"][key] for q in qs];lat=[q["latency"] for q in v if q["latency"] is not None]
            r={}
            for phase in ("pre","end"):
                p=[q[phase] for q in v];r[phase]=dict(joint=sum(x["joint"] for x in p),sign=sum(x["sign"] for x in p),rank3=sum(x["valid"] for x in p),
                    a_mae=float(np.mean([x["a_abs"] for x in p])),b_mre=float(np.mean([x["b_rel"] for x in p])),condition_median=float(np.median([x["condition"] for x in p if x["condition"] is not None])),
                    a_error_sd=float(np.std([x["theta"][0]-(.65 if world=="pole" and phase=="end" else .92) for x in p])),
                    b_error_sd=float(np.std([x["theta"][1]-(base.gain(q["seed"])*(-1 if world=="gain" and phase=="end" else 1)) for x,q in zip(p,qs)])),ess=float(np.mean([x["ess"] for x in p])))
            r.update(relocked=len(lat) if world!="static" else None,median_latency=float(np.median(lat)) if lat else None,censored_median=float(np.median([q["latency"] if q["latency"] is not None else 4000 for q in v])) if world!="static" else None,
              post_a_mae=float(np.mean([q["post_a_mae"] for q in v])),post_b_mre=float(np.mean([q["post_b_mre"] for q in v])))
            for ph in ("pre","post"):
                for variant in ("normal","short_c"):
                    a=ph+"_"+variant;r[a]={m:float(np.mean([q[a][m] for q in v])) for m in ("mse","lag1","lag10")}
            result[world][key]=r
    g=result["static"]["L6_Hinf"]["end"]
    return dict(primary_pass=bool(g["joint"]>=18 and g["sign"]==20 and g["rank3"]==20),worlds=result,rows=rows)
def selftest():
    z=behavior(999,"static",240);orig,_=base.simulate(999,"online_9a0","train",240,base.init(999,"online_9a0"))
    assert np.allclose(z["u"],orig["u"],atol=1e-14) and np.allclose(z["x"][1:],orig["x_next"],atol=1e-14)
    r=replay(z)
    for t in (200,220,240):
        ix=np.where(r["ticks"]==t)[0][0]
        for k,(l,h) in enumerate((l,h) for l in LS for h in HS):assert np.allclose(r["theta"][ix,k],batch(z,t,l,h),atol=1e-8)
    # noiseless rich synthetic transitions, independent instruments
    rr=np.random.default_rng(999);n=240;eta=rr.normal(size=n);u=eta.copy();o=np.zeros(n+1)
    for t in range(n):o[t+1]=.92*o[t]-.4*u[t]+.1
    q=replay(dict(o=o,u=u,eta=eta));assert np.allclose(q["theta"][-1],[.92,-.4,.1],atol=1e-8)
    a,b=truth(999,"gain",8000);assert b[3999]==-.4 and b[4000]==.4
    a,b=truth(999,"pole",8000);assert a[3999]==.92 and a[4000]==.65
    e=RecursiveIV();shapes=[e.zz.shape,e.zx.shape,e.zy.shape,e.ring.shape]
    for t in range(240):e.receive(o[t],t);e.execute(o[t],u[t],eta[t])
    assert shapes==[e.zz.shape,e.zx.shape,e.zy.shape,e.ring.shape]
    print("PASS recursive/batch equality, noiseless recovery, matched behavior, switch indexing, fixed dimensions",flush=True)
def main():
    p=argparse.ArgumentParser();p.add_argument("--selftest",action="store_true");p.add_argument("--out",type=pathlib.Path);a=p.parse_args()
    selftest()
    if a.selftest:return
    if a.out is None:p.error("--out required")
    a.out.mkdir(parents=True,exist_ok=True)
    if list(a.out.glob("*.npz")) or (a.out/"status.json").exists():raise RuntimeError("fresh output required")
    root=pathlib.Path(__file__).resolve().parents[1];start=time.time()
    state=dict(commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip(),source_hashes={n:hashlib.sha256((root/n).read_bytes()).hexdigest() for n in ("primitives/closed_loop_9a0.py","primitives/recursive_iv_9a_mem.py","primitives/ROUND9A_MEM_PREREG.md")},phase="running",total=60,completed=0,failed=0)
    def save():
        tmp=a.out/"status.tmp";tmp.write_text(json.dumps(state,indent=2));tmp.replace(a.out/"status.json")
    save();rows=[]
    with cf.ProcessPoolExecutor(max_workers=10) as ex:
        fs={ex.submit(job,s,w,str(a.out)):(s,w) for s in SEEDS for w in WORLDS}
        for f in cf.as_completed(fs):
            try:
                q=f.result();rows.append(q);state["completed"]+=1;print(f'{state["completed"]}/60 {q["world"]} s{q["seed"]}',flush=True)
            except Exception as e:state["failed"]+=1;print("FAILED",fs[f],repr(e),flush=True)
            save()
    state["seconds"]=time.time()-start
    if state["failed"]:state["phase"]="failed";save();raise SystemExit(1)
    rows.sort(key=lambda q:(q["world"],q["seed"]));q=summarize(rows)
    (a.out/"summary.json").write_text(json.dumps(q,indent=2,allow_nan=False));state.update(phase="finished",primary_pass=q["primary_pass"]);save()
    print("Static primary",q["primary_pass"],q["worlds"]["static"]["L6_Hinf"]["end"],flush=True)
if __name__=="__main__":main()
