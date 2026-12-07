"""Identification-only follow-up. No altered actor and no re-run of original seeds."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import argparse, concurrent.futures as cf, hashlib,json,pathlib,subprocess,sys,time
import numpy as np
import closed_loop_9a0 as base
SEEDS=tuple(range(20,40))
CHECKS=(200,1000,2000,3000,4000)
MODES=("ols","partial_iv","external_iv","clean_ls","clean_minus_d")
WEIGHTS=("expanding","forgetting")
def estimate(X,Z,y,w):
    norm=w.sum(); C=(Z.T@(w[:,None]*X))/norm; v=Z.T@(w*y)/norm
    t,_,rank,s=np.linalg.lstsq(C,v,rcond=None)
    return dict(theta=t.tolist(),rank=int(rank),singular=s.tolist(),condition=float(s[0]/s[-1]) if s[-1]>0 else None)
def assess(z,b,end):
    sl=slice(1,end-1);n=end-2
    o=z["o"];u=z["u"];x=z["x"];eta=z["eta"];d=z["disturbance"].sum(1)
    X=np.c_[o[sl],u[sl],np.ones(n)];y=o[2:end]
    Xc=np.c_[x[sl],u[sl],np.ones(n)];yc=x[2:end]
    Zp=np.c_[o[sl],eta[sl],np.ones(n)]
    Ze=np.c_[eta[:end-2],eta[sl],np.ones(n)]
    modes={"ols":(X,X,y),"partial_iv":(X,Zp,y),"external_iv":(X,Ze,y),
           "clean_ls":(Xc,Xc,yc),"clean_minus_d":(Xc,Xc,yc-d[sl])}
    out={}
    for name,(F,Z,Y) in modes.items():
        for weight in WEIGHTS:
            w=np.ones(n) if weight=="expanding" else .995**np.arange(n-1,-1,-1)
            q=estimate(F,Z,Y,w);t=np.array(q["theta"])
            q.update(b_rel=float(abs(t[1]-b)/abs(b)),a_abs=float(abs(t[0]-.92)),sign=bool(np.sign(t[1])==np.sign(b)))
            if name=="clean_minus_d" and q["rank"]==3:assert np.max(np.abs(t-[.92,b,0]))<1e-8
            out[name+"_"+weight]=q
    e=y-X@np.array([.92,b,0])
    corr=lambda v:float(np.corrcoef(v,e)[0,1])
    out["truth_residual_correlations"]={k:corr(v) for k,v in (("u",u[sl]),("eta",eta[sl]),("lag_eta",eta[:end-2]),("o",o[sl]))}
    out["behavior_rls"]=z["theta"][end-1].tolist()
    return out
def job(s,out):
    z,_=base.simulate(s,"online_9a0","train",base.TRAIN,base.init(s,"online_9a0"))
    p=pathlib.Path(out)/f"seed_{s}.npz";np.savez_compressed(p,**z)
    q=dict(seed=s,b=base.gain(s),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),checks={str(t):assess(z,base.gain(s),t) for t in CHECKS})
    p.with_suffix(".json").write_text(json.dumps(q,indent=2,allow_nan=False))
    return q
def summary(rows):
    out={}
    for m in MODES:
        for w in WEIGHTS:
            key=m+"_"+w;qs=[q["checks"]["4000"][key] for q in rows]
            out[key]=dict(sign=sum(q["sign"] for q in qs),b_precise=sum(q["b_rel"]<=.15 for q in qs),a_precise=sum(q["a_abs"]<=.10 for q in qs),
                joint=sum(q["rank"]==3 and q["sign"] and q["b_rel"]<=.15 and q["a_abs"]<=.10 for q in qs),rank3=sum(q["rank"]==3 for q in qs),
                b_mean_relative=float(np.mean([q["b_rel"] for q in qs])),a_mean_absolute=float(np.mean([q["a_abs"] for q in qs])),
                median_condition=float(np.median([q["condition"] for q in qs if q["condition"] is not None])))
    r=out["external_iv_expanding"]
    return dict(primary_pass=bool(r["sign"]==20 and r["b_precise"]>=18 and r["a_precise"]>=18 and r["joint"]>=18 and r["rank3"]==20),arms=out,rows=rows)
def selftest():
    r=np.random.default_rng(999);X=np.c_[r.normal(size=(1000,2)),np.ones(1000)];theta=np.array([.92,-.4,0.]);Y=X@theta
    assert np.allclose(estimate(X,X,Y,np.ones(len(Y)))["theta"],theta)
    Z=X.copy();Z[:,:2]*=[2.,-3.];assert np.allclose(estimate(X,Z,Y,np.ones(len(Y)))["theta"],theta)
    z,_=base.simulate(999,"online_9a0","train",220,base.init(999,"online_9a0"));assess(z,base.gain(999),200)
    print("PASS moment solve, matched windows, oracle recovery",flush=True)
def main():
    p=argparse.ArgumentParser();p.add_argument("--selftest",action="store_true");p.add_argument("--out",type=pathlib.Path);a=p.parse_args()
    selftest()
    if a.selftest:return
    if a.out is None:p.error("--out required")
    a.out.mkdir(parents=True,exist_ok=True)
    if list(a.out.glob("seed_*")) or (a.out/"status.json").exists():raise RuntimeError("fresh directory required")
    root=pathlib.Path(__file__).resolve().parents[1];start=time.time()
    state=dict(commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip(),source_hashes={n:hashlib.sha256((root/n).read_bytes()).hexdigest() for n in ("primitives/closed_loop_9a0.py","primitives/identify_9a_id.py","primitives/ROUND9A_ID_PREREG.md")},phase="running",total=20,completed=0,failed=0)
    def save():
        p=a.out/"status.tmp";p.write_text(json.dumps(state,indent=2));p.replace(a.out/"status.json")
    save();rows=[]
    with cf.ProcessPoolExecutor(max_workers=10) as ex:
        fs={ex.submit(job,s,str(a.out)):s for s in SEEDS}
        for f in cf.as_completed(fs):
            try:
                q=f.result();rows.append(q);state["completed"]+=1
                k=q["checks"]["4000"]["external_iv_expanding"];print(f'{state["completed"]}/20 seed={q["seed"]} external IV={np.round(k["theta"],4)}',flush=True)
            except Exception as e:state["failed"]+=1;print("FAILED",fs[f],repr(e),flush=True)
            save()
    state["seconds"]=time.time()-start
    if state["failed"]:state["phase"]="failed";save();raise SystemExit(1)
    q=summary(sorted(rows,key=lambda v:v["seed"]));(a.out/"summary.json").write_text(json.dumps(q,indent=2,allow_nan=False));state.update(phase="finished",primary_pass=q["primary_pass"]);save();print(json.dumps({k:v for k,v in q.items() if k!="rows"},indent=2),flush=True)
if __name__=="__main__":main()
