"""Frozen 9A0 protocol. Read ROUND9A0_PREREG.md before changing anything."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
os.environ["MKL_NUM_THREADS"]="1"
import argparse, concurrent.futures as cf, hashlib, json, math, pathlib, subprocess, sys, time
import numpy as np
A=.92; R=.05; LAM=.995; LR=.02; W=200
TRAIN=4000; EVAL=1000; SEEDS=tuple(range(20))
ARMS=("online_9a0","zero","random_dither","random_effort","frozen_init",
      "known_plant_ref","ablate_model_only","ablate_actor_only","yoked_replay")
def rng(s,tag):return np.random.default_rng(np.random.SeedSequence([s,tag]))
def streams(s,phase,n):
    tag=100 if phase=="train" else 200
    d=[]
    for off,rho,sigma in ((1,.55,.08),(2,.985,.10)):
        r=rng(s,tag+off); q=np.empty(n);q[0]=r.normal(0,sigma)
        noise=r.normal(0,sigma*np.sqrt(1-rho*rho),n-1)
        for i in range(1,n):q[i]=rho*q[i-1]+noise[i-1]
        d.append(q)
    eps=rng(s,tag+3).normal(0,.05,n+1)
    eta=rng(s,104).normal(size=n)*np.maximum(.05,.25*.9985**np.arange(n)) if phase=="train" else np.zeros(n)
    return np.array(d),eps,eta
def gain(s):return .4 if s%2==0 else -.4
def lqr(b):
    c=R*(1-A*A)-b*b
    p=(-c+np.sqrt(c*c+4*b*b*R))/(2*b*b)
    return -A*b*p/(R+b*b*p)
def actor_loss_grad(theta,k,o):
    v=np.array([o,1.]);q=np.tanh(k@v)
    pred=theta[0]*o+theta[1]*q+theta[2]
    return .5*(pred*pred+R*q*q),(theta[1]*pred+R*q)*(1-q*q)*v
def rls(theta,P,phi,e):
    v=P@phi; g=v/(LAM+phi@v)
    P=(P-np.outer(g,v))/LAM
    return theta+g*e,(P+P.T)*.5
def init(s,arm):
    th=np.zeros(3)
    if arm=="ablate_actor_only":th[1]=rng(s,401).normal(0,.05)
    if arm=="known_plant_ref":th[:2]=A,gain(s)
    return th,np.eye(3)*10,np.zeros(2)
def simulate(s,arm,phase,n,state,donor=None):
    d,eps,eta=streams(s,phase,n);b=gain(s)
    theta,P,k=[q.copy() for q in state];x=0.;phi=None
    train=phase=="train"; learn_m=train and arm in ("online_9a0","ablate_model_only")
    learn_k=train and arm in ("online_9a0","ablate_actor_only")
    if arm in ("random_effort","yoked_replay"):assert donor is not None and len(donor)==n
    z={key:np.empty(n) for key in ("x","x_next","o","u","eta","prediction","prediction_mse","loss","nominal_param_error","gram_min","gram_cond","saturated")}
    z.update(theta=np.empty((n,3)),k=np.empty((n,2)),P=np.empty((n,3,3)),gradient=np.empty((n,2)),phi=np.empty((n,3)),disturbance=d.T.copy(),obs_noise=eps[:-1].copy(),terminal_obs_noise=np.array(eps[-1]))
    G=np.zeros((3,3));ring=np.zeros((W,3))
    for t in range(n):
        o=x+eps[t];p=e=np.nan
        if phi is not None:
            p=float(phi@theta);e=o-p
            if learn_m:theta,P=rls(theta,P,phi,e)
        _,g=actor_loss_grad(theta,k,o)
        if learn_k:k-=LR*g
        if arm=="zero":u=0.
        elif arm in ("random_dither","ablate_model_only"):u=float(np.clip(eta[t],-1,1))
        elif arm in ("random_effort","yoked_replay"):u=float(donor[t])
        elif arm=="known_plant_ref":u=float(np.clip(lqr(b)*o+eta[t],-1,1))
        else:u=float(np.clip(np.tanh(k@np.array([o,1.]))+eta[t],-1,1))
        phi=np.array([o,u,1.]);idx=t%W
        G+=np.outer(phi,phi)-np.outer(ring[idx],ring[idx]);ring[idx]=phi
        eig=np.linalg.eigvalsh((G+G.T)*.5/min(W,t+1))
        nxt=A*x+b*u+d[:,t].sum()
        vals=(x,nxt,o,u,eta[t],p,e*e,.5*(nxt*nxt+R*u*u),np.linalg.norm(theta-[A,b,0]),eig[0],eig[-1]/eig[0] if eig[0]>0 else np.inf,float(abs(u)==1))
        for key,v in zip(("x","x_next","o","u","eta","prediction","prediction_mse","loss","nominal_param_error","gram_min","gram_cond","saturated"),vals):z[key][t]=v
        z["theta"][t]=theta;z["k"][t]=k;z["P"][t]=P;z["gradient"][t]=g;z["phi"][t]=phi
        if not np.isfinite(nxt) or not np.isfinite(theta).all() or not np.isfinite(P).all() or not np.isfinite(k).all():raise FloatingPointError((s,arm,phase,t))
        if t%200==0 and np.linalg.eigvalsh(P)[0]<=0:raise FloatingPointError(("P not positive",s,arm,t))
        x=nxt
    return z,(theta,P,k)
def metrics(z):
    u=z["u"];g=z["gram_min"];window=g[1000:] if len(u)>1000 else g[W-1:]
    return dict(mse=float(np.mean(z["x_next"]**2)),prediction_mse=float(np.nanmean(z["prediction_mse"])),
       regulation_loss=float(np.mean(z["loss"])),action_rms=float(np.sqrt(np.mean(u*u))),action_variance=float(np.var(u)),
       saturation=float(np.mean(z["saturated"])),near_saturation=float(np.mean(np.abs(u)>=.99)),
       action_delta_rms=float(np.sqrt(np.mean(np.diff(u)**2))),sign_reversal=float(np.mean(u[1:]*u[:-1]<0)),
       gram_fraction=float(np.mean(window>=.001)) if len(window) else None,theta=z["theta"][-1].tolist(),k=z["k"][-1].tolist())
def pair_signflip(d):
    d=np.asarray(d,dtype=float);s=np.array([0.])
    for v in d:s=np.concatenate((s+v,s-v))
    obs=float(d.sum());tol=1e-12*max(1.,float(np.abs(d).sum()))
    return float(np.mean(s>=obs-tol))
def run_seed(s,out):
    out=pathlib.Path(out);out.mkdir(parents=True,exist_ok=True)
    tr0,st=simulate(s,"online_9a0","train",TRAIN,init(s,"online_9a0"))
    ev0,_=simulate(s,"online_9a0","eval",EVAL,st)
    results=[]
    for arm in ARMS:
        if arm=="online_9a0":tr,ev=tr0,ev0
        else:
            t_donor=e_donor=None
            if arm=="random_effort":
                t_donor=rng(s,301).permutation(tr0["u"]);e_donor=rng(s,302).permutation(ev0["u"])
            elif arm=="yoked_replay":t_donor=tr0["u"];e_donor=tr0["u"][-EVAL:]
            tr,st=simulate(s,arm,"train",TRAIN,init(s,arm),t_donor)
            ev,_=simulate(s,arm,"eval",EVAL,st,e_donor)
        assert np.array_equal(tr["disturbance"],tr0["disturbance"]) and np.array_equal(ev["disturbance"],ev0["disturbance"])
        assert np.array_equal(tr["obs_noise"],tr0["obs_noise"]) and np.array_equal(ev["obs_noise"],ev0["obs_noise"])
        assert np.all(ev["theta"]==ev["theta"][0]) and np.all(ev["k"]==ev["k"][0])
        assert np.array_equal(tr["phi"][:,1],tr["u"]) and np.array_equal(ev["phi"][:,1],ev["u"])
        if arm=="random_effort":
            assert np.array_equal(np.sort(tr["u"]),np.sort(tr0["u"])) and np.array_equal(np.sort(ev["u"]),np.sort(ev0["u"]))
        if arm=="yoked_replay":assert np.array_equal(tr["x_next"],tr0["x_next"])
        name=f"{arm}_s{s:02d}";p=out/(name+".npz")
        with p.with_suffix(".tmp").open("wb") as f:np.savez_compressed(f,**{phase+"_"+k:v for phase,z in (("train",tr),("eval",ev)) for k,v in z.items()})
        p.with_suffix(".tmp").replace(p)
        q=dict(seed=s,arm=arm,b=gain(s),train=metrics(tr),eval=metrics(ev),sha256=hashlib.sha256(p.read_bytes()).hexdigest())
        j=p.with_suffix(".json");j.with_suffix(".tmp").write_text(json.dumps(q,allow_nan=False,indent=2));j.with_suffix(".tmp").replace(j);results.append(q)
    return results
def summarize(rows):
    assert len(rows)==180 and len({(q["seed"],q["arm"]) for q in rows})==180
    arm={a:sorted((q for q in rows if q["arm"]==a),key=lambda q:q["seed"]) for a in ARMS}
    on=arm["online_9a0"]
    ms={a:np.array([q["eval"]["mse"] for q in v]) for a,v in arm.items()}
    b=np.array([q["b"] for q in on]);bh=np.array([q["train"]["theta"][1] for q in on])
    signs=int(np.sum(np.sign(b)==np.sign(bh)));precise=int(np.sum(np.abs(bh-b)/np.abs(b)<=.15))
    gram=np.array([q["train"]["gram_fraction"] for q in on])
    sat=np.array([q["eval"]["saturation"] for q in on])
    ratio={a:float(ms["online_9a0"].mean()/ms[a].mean()) for a in ("zero","random_effort","yoked_replay")}
    pv={a:pair_signflip(ms[a]-ms["online_9a0"]) for a in ("random_effort","yoked_replay")}
    wins=int(np.sum(ms["online_9a0"]<ms["zero"]))
    gates=dict(G1=signs==20 and precise>=18,G2=bool(np.all(gram>=.95)),G3=ratio["zero"]<=.35 and wins==20,
        G4=all(ratio[a]<=.5 and pv[a]<.01 for a in pv),G5=bool(np.all(sat<=.10)))
    return dict(gates=gates,passed=all(gates.values()),sign_correct=signs,gain_precise=precise,gram_passing=int(np.sum(gram>=.95)),
        gram_pooled=float(gram.mean()),zero_wins=wins,ratios=ratio,p_values=pv,saturation_pooled=float(sat.mean()),saturation_max=float(sat.max()),
        arms={a:{"eval_mse":float(ms[a].mean()),"eval_effort_rms":float(np.sqrt(np.mean([q["eval"]["action_rms"]**2 for q in v]))),"train_pred_mse":float(np.mean([q["train"]["prediction_mse"] for q in v]))} for a,v in arm.items()},rows=rows)
def selftest():
    rr=rng(999,9)
    for _ in range(30):
        th=rr.normal(size=3);k=rr.normal(size=2);o=float(rr.normal());_,g=actor_loss_grad(th,k,o)
        for j in range(2):
            delta=np.eye(2)[j]*1e-6
            num=(actor_loss_grad(th,k+delta,o)[0]-actor_loss_grad(th,k-delta,o)[0])/2e-6
            assert abs(num-g[j])<1e-6
    th,P,_=init(999,"online_9a0");truth=np.array([.92,-.4,.1])
    for _ in range(1000):
        phi=np.r_[rr.normal(size=2),1.];th,P=rls(th,P,phi,float(phi@(truth-th)))
    assert np.max(abs(th-truth))<1e-3
    assert pair_signflip(np.array([1.,2.,3.]))==.125
    s=999;n=220
    tr,st=simulate(s,"online_9a0","train",n,init(s,"online_9a0"))
    assert np.isnan(tr["prediction"][0]);assert np.allclose(tr["prediction"][1:],np.sum(tr["phi"][:-1]*tr["theta"][:-1],axis=1))
    for arm in ARMS:
        donor=tr["u"] if arm in ("random_effort","yoked_replay") else None
        q,qst=simulate(s,arm,"train",n,init(s,arm),donor)
        ev,_=simulate(s,arm,"eval",n,qst,donor)
        assert np.array_equal(q["disturbance"],tr["disturbance"])
        assert not np.array_equal(q["disturbance"],ev["disturbance"])
        assert np.allclose(q["x_next"],A*q["x"]+gain(s)*q["u"]+q["disturbance"].sum(axis=1))
        assert np.array_equal(q["phi"][:,1],q["u"])
        assert np.all(ev["theta"]==qst[0]) and np.all(ev["k"]==qst[2])
        if arm=="ablate_actor_only":assert not np.any(q["k"])
        if arm=="yoked_replay":assert np.array_equal(q["x_next"],tr["x_next"])
    print("PASS finite difference, noiseless RLS, causal prediction, stream isolation, replay, frozen evaluation, exact sign-flip",flush=True)
def main():
    p=argparse.ArgumentParser();p.add_argument("--selftest",action="store_true");p.add_argument("--out",type=pathlib.Path);p.add_argument("--workers",type=int,default=10);a=p.parse_args()
    if a.selftest:selftest();return
    if a.out is None:p.error("--out required")
    a.out.mkdir(parents=True,exist_ok=True)
    if list(a.out.glob("*.npz")) or (a.out/"status.json").exists():raise RuntimeError("fresh formal output directory required")
    selftest()
    commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=pathlib.Path(__file__).resolve().parents[1],text=True).strip()
    root=pathlib.Path(__file__).resolve().parents[1]
    src={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in ("primitives/closed_loop_9a0.py","primitives/ROUND9A0_PREREG.md")}
    status=dict(phase="running",commit=commit,source_hashes=src,total=180,completed=0,failed=0,started=time.time(),workers=a.workers,python=sys.version,numpy=np.__version__,results=[])
    def save():
        tmp=a.out/"status.tmp";tmp.write_text(json.dumps(status,indent=2,allow_nan=False));tmp.replace(a.out/"status.json")
    save();rows=[]
    print("9A0",commit,"20 seeds x 9 arms; 900000 interactions; workers",a.workers,flush=True)
    with cf.ProcessPoolExecutor(max_workers=a.workers) as pool:
        jobs={pool.submit(run_seed,s,str(a.out)):s for s in SEEDS}
        for f in cf.as_completed(jobs):
            s=jobs[f]
            try:
                r=f.result();rows+=r;status["completed"]+=len(r);status["results"].append({"seed":s,"completed":len(r)})
                on=r[0];print(f'{status["completed"]:3}/180 seed={s:02} b_hat={on["train"]["theta"][1]:+.4f} eval MSE={on["eval"]["mse"]:.6f}',flush=True)
            except Exception as e:
                status["failed"]+=1;status["results"].append({"seed":s,"error":repr(e)});print("FAILED",s,repr(e),flush=True)
            save()
    status["elapsed_seconds"]=time.time()-status["started"]
    if status["failed"] or len(rows)!=180:status["phase"]="failed";save();raise SystemExit(1)
    summary=summarize(rows);(a.out/"summary.json").write_text(json.dumps(summary,indent=2,allow_nan=False))
    status["phase"]="finished";status["gates"]=summary["gates"];status["passed"]=summary["passed"];save()
    print(json.dumps({k:v for k,v in summary.items() if k!="rows"},indent=2),flush=True)
    print("Formal gates:", "PASS" if summary["passed"] else "FAIL (no retrospective tuning)",flush=True)
if __name__=="__main__":main()
