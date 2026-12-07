"""D6 exploratory adaptive capability loss in local public goods ecology."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time
N=64; T=3200; SHOCK=2000; SEEDS=range(230,242); COSTS=(.012,.025)
ARMS={"fixed":(.5,"none"),"private":(0.,"reversible"),"shared50":(.5,"reversible"),"shared80":(.8,"reversible"),"loss50":(.5,"loss"),"loss80":(.8,"loss")}
COLS="both single neither producerA producerB fulfilled fitness poolA poolB dependent pool_error".split()
def rng(s,k):return np.random.default_rng(np.random.SeedSequence([s,k]))
def run(s,cost,arm):
    leak,mode=ARMS[arm];g=np.ones((N,2),bool);pool=np.zeros((N,2))
    r=rng(s,1);updates=r.random((T,N));choose=r.random((T,N));copy=r.random((T,N));mut=r.random((T,N,2));shock=rng(s,2).choice(N,N//5,replace=False)
    trace=np.empty((T,len(COLS)));genes=np.empty((T,N,2),bool);stocks=np.empty((T,N,2),np.float32)
    for t in range(T):
        if t==SHOCK:g[shock]=False
        production=.12*g;private=production*(1-leak);public=production*leak
        before=pool.sum(axis=0);pool+=public
        pool=.6*pool+.2*np.roll(pool,1,axis=0)+.2*np.roll(pool,-1,axis=0)
        lost=.08*pool;pool-=lost
        use=np.minimum(pool,np.maximum(0.,.08-private));pool-=use
        intake=np.minimum(.08,private+use);fit=intake.min(axis=1)-.025-cost*g.sum(axis=1)
        error=float(np.max(abs(pool.sum(axis=0)-before-public.sum(axis=0)+lost.sum(axis=0)+use.sum(axis=0))))
        assert error<1e-9 and np.min(pool)>=-1e-12
        k=g.sum(axis=1);missing=~g
        trace[t]=[(k==2).mean(),(k==1).mean(),(k==0).mean(),g[:,0].mean(),g[:,1].mean(),(intake.min(axis=1)>=.08-1e-10).mean(),fit.mean(),*pool.mean(axis=0),((use>=.04)&missing).sum()/max(1,missing.sum()),error]
        genes[t]=g;stocks[t]=pool
        neighbor=(np.arange(N)+np.where(choose[t]<.5,-1,1))%N
        prob=1/(1+np.exp(-np.clip(80*(fit[neighbor]-fit),-30,30)))
        mask=(updates[t]<.08)&(copy[t]<prob);new=g[neighbor[mask]].copy()
        if mode=="reversible":new^=mut[t,mask]<.015
        if mode=="loss":new&=mut[t,mask]>=.015
        g[mask]=new
    return trace,genes,stocks,shock
def metrics(a):
    pre=a[SHOCK-300:SHOCK].mean(axis=0);late=a[-300:].mean(axis=0);post=a[SHOCK:SHOCK+200].mean(axis=0)
    return {**{f"pre_{k}":float(v) for k,v in zip(COLS,pre)},**{f"late_{k}":float(v) for k,v in zip(COLS,late)},**{f"post_{k}":float(v) for k,v in zip(COLS,post)}}
def job(s,cost,out):
    rows=[]
    for arm in ARMS:
        a,g,p,shock=run(s,cost,arm);f=pathlib.Path(out)/f"{arm}_s{s}_c{cost}.npz"
        np.savez_compressed(f,trace=a,genes=g,pool=p,shock=shock,columns=np.array(COLS))
        rows.append(dict(seed=s,cost=cost,arm=arm,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),**metrics(a)))
    return rows
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",type=pathlib.Path,required=True);a=p.parse_args();a.out.mkdir(exist_ok=True)
    assert not list(a.out.glob("*.npz"));root=pathlib.Path(__file__).resolve().parents[1];start=time.time();commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip();rows=[]
    with cf.ProcessPoolExecutor(max_workers=10) as ex:
        fs={ex.submit(job,s,c,str(a.out)):(s,c) for s in SEEDS for c in COSTS}
        for f in cf.as_completed(fs):
            rows+=f.result();print(len(rows),"/144",fs[f],flush=True)
    out={}
    for c in COSTS:
        out[str(c)]={}
        for arm in ARMS:
            q=[r for r in rows if r["cost"]==c and r["arm"]==arm];assert len(q)==12
            out[str(c)][arm]={k:float(np.mean([r[k] for r in q])) for k in q[0] if k.startswith(("pre_","late_","post_"))}
    result=dict(commit=commit,seconds=time.time()-start,rows=rows,arms=out)
    (a.out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False))
    print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2),flush=True)
if __name__=="__main__":main()
