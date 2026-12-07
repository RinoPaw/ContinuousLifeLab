"""D7 compartmental resource closure and local lineage retention."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time
N=96;G=8;K=12;T=3000;SEEDS=range(242,254);COSTS=(.012,.025)
ARMS={"global_global":(False,False),"local_global":(True,False),"global_local":(False,True),"local_local":(True,True)}
COLS="occupancy both single neither fully_supplied mean_energy empty_groups births deaths energy_error pool_error producersA producersB".split()
def rng(s,k):return np.random.default_rng(np.random.SeedSequence([s,k]))
def run(s,cost,arm):
    local_pool,local_birth=ARMS[arm];ng=G if local_pool else 1;span=N//ng
    live=np.ones(N,bool);gene=np.ones((N,2),bool);E=np.full(N,.35);pool=np.zeros((ng,2))
    rr=rng(s,1);turn=rr.random((T,N));attempt=rr.random((T,N));rank=rr.random((T,N));target=rr.random((T,N));mutation=rr.random((T,N,2))
    r=rng(s,2);shock=np.array([r.choice(N,19,replace=False),r.choice(N,19,replace=False)])
    a=np.empty((T,len(COLS)));states=np.empty((T,N),np.uint8);energies=np.empty((T,N),np.float32);pools=np.empty((T,ng,2),np.float32)
    for t in range(T):
        if t in (1000,2200):gene[shock[0 if t==1000 else 1]]=False
        prev=float(E.sum());prior=pool.copy();prod=.12*gene*live[:,None];priv=prod*.5;public=prod*.5
        pool+=public.reshape(ng,span,2).sum(axis=1);decay=.08*pool;pool-=decay
        unmet=np.maximum(0.,.08-priv)*live[:,None];demand=unmet.reshape(ng,span,2).sum(axis=1)
        used=np.minimum(pool,demand);pool-=used
        alloc=unmet*np.repeat(np.divide(used,demand,out=np.zeros_like(used),where=demand>0),span,axis=0)
        pe=float(np.max(abs(pool-prior-public.reshape(ng,span,2).sum(axis=1)+decay+used)))
        intake=np.minimum(.08,priv+alloc).min(axis=1)*live
        full=(intake>=.08-1e-10)&live
        expense=(.025+cost*gene.sum(axis=1))*live;raw=E+intake-expense
        spill=np.maximum(raw-1,0);deficit=np.maximum(-raw,0);E=np.clip(raw,0,1)
        dead=live&((E<=0)|(turn[t]<.002));deathloss=float(E[dead].sum());E[dead]=0;live[dead]=False;gene[dead]=False
        eligible=live&(E>=.45)&(attempt[t]<.08);births=0
        for j in range(G if local_birth else 1):
            ids=np.arange(j*K,(j+1)*K) if local_birth else np.arange(N)
            p=ids[eligible[ids]];v=ids[~live[ids]]
            k=min(len(p),len(v))
            if not k:continue
            p=p[np.argsort(rank[t,p])[:k]];v=v[np.argsort(target[t,v])[:k]]
            E[p]-=.22;E[v]=.20;gene[v]=gene[p]^(mutation[t,v]<.035);live[v]=True;births+=k
        err=abs(E.sum()-prev-intake.sum()+expense.sum()+spill.sum()-deficit.sum()+deathloss+.02*births)
        assert err<1e-8 and pe<1e-9 and pool.min()>=-1e-10
        count=gene.sum(axis=1);n=max(1,int(live.sum()))
        a[t]=[live.mean(),((count==2)&live).sum()/n,((count==1)&live).sum()/n,((count==0)&live).sum()/n,full.sum()/N,E.sum()/n,(~live.reshape(G,K).any(axis=1)).sum(),births,dead.sum(),err,pe,(gene[:,0]&live).mean(),(gene[:,1]&live).mean()]
        states[t]=live.astype(np.uint8)*(1+gene[:,0].astype(np.uint8)+2*gene[:,1].astype(np.uint8));energies[t]=E;pools[t]=pool
    return a,states,energies,pools,shock
def metrics(a):
    out={}
    for name,sl in (("pre",slice(700,1000)),("post",slice(1000,1200)),("mid",slice(1900,2200)),("late",slice(2700,3000))):
        out.update({name+"_"+k:float(x) for k,x in zip(COLS,a[sl].mean(axis=0))})
    out.update(birth_total=int(a[:,7].sum()),death_total=int(a[:,8].sum()),extinct=bool(a[-1,0]==0),energy_max=float(a[:,9].max()),pool_max=float(a[:,10].max()))
    return out
def job(s,c,out):
    rows=[]
    for arm in ARMS:
        a,g,e,p,shock=run(s,c,arm);f=pathlib.Path(out)/f"{arm}_s{s}_c{c}.npz"
        np.savez_compressed(f,trace=a,states=g,energy=e,pool=p,shock=shock,columns=np.array(COLS))
        rows.append(dict(seed=s,cost=c,arm=arm,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),**metrics(a)))
    return rows
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",required=True,type=pathlib.Path);a=p.parse_args();a.out.mkdir(exist_ok=True)
    assert not list(a.out.glob("*.npz"));root=pathlib.Path(__file__).resolve().parents[1];start=time.time();commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip();rows=[]
    with cf.ProcessPoolExecutor(max_workers=10) as ex:
        fs={ex.submit(job,s,c,str(a.out)):(s,c) for s in SEEDS for c in COSTS}
        for f in cf.as_completed(fs):
            rows+=f.result();print(len(rows),"/96",fs[f],flush=True)
    out={}
    for c in COSTS:
        out[str(c)]={}
        for arm in ARMS:
            q=[r for r in rows if r["cost"]==c and r["arm"]==arm];assert len(q)==12
            out[str(c)][arm]={k:float(np.mean([r[k] for r in q])) for k in q[0] if k.startswith(("pre_","post_","mid_","late_")) or k in ("birth_total","death_total","extinct")}
    result=dict(commit=commit,seconds=time.time()-start,rows=rows,arms=out)
    (a.out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False));print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2),flush=True)
if __name__=="__main__":main()
