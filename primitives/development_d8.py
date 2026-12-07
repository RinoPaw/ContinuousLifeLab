"""D8: local boundary material investment and scaffold withdrawal."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time
N=96;T=3600;SEEDS=range(334,346);COSTS=(.012,.025)
ARMS=("open","fixed","endogenous","scaffold")
COLS="occupancy both single neither full_supply mean_energy material mean_perm scaffold_material other_material barrier_cost births deaths energy_error pool_error flux".split()
def rng(s,k):return np.random.default_rng(np.random.SeedSequence([s,k]))
def run(s,cost,arm):
    live=np.ones(N,bool);gene=np.ones((N,2),bool);E=np.full(N,.35);pool=np.zeros((N,2));m=np.zeros(N)
    scaffold=np.arange(N)%12==11;rr=rng(s,1);turn=rr.random((T,N));attempt=rr.random((T,N));rank=rr.random((T,N));direction=rr.random((T,N));cross=rr.random((T,N));mutation=rr.random((T,N,2))
    r=rng(s,2);shock=np.array([r.choice(N,19,replace=False),r.choice(N,19,replace=False)])
    a=np.empty((T,len(COLS)));states=np.empty((T,N),np.uint8);energies=np.empty((T,N),np.float32);pools=np.empty((T,N,2),np.float32);materials=np.empty((T,N),np.float32);perms=np.empty((T,N),np.float32)
    for t in range(T):
        if t in (1200,2400):gene[shock[0 if t==1200 else 1]]=False
        prev=E.sum();oldpool=pool.sum(axis=0);prod=.12*gene*live[:,None];private=prod*.5;public=prod*.5
        perm=np.exp(-4*m)
        if arm=="fixed" or (arm=="scaffold" and t<800):perm=np.where(scaffold,np.minimum(.05,perm),perm)
        pool+=public
        flow=.20*perm[:,None]*(pool-np.roll(pool,-1,axis=0));pool+=np.roll(flow,1,axis=0)-flow
        decay=.08*pool;pool-=decay;used=np.minimum(pool,np.maximum(0.,.08-private)*live[:,None]);pool-=used
        intake=np.minimum(.08,private+used).min(axis=1)*live;full=(intake>=.08-1e-10)&live
        pe=float(max(abs(pool.sum(axis=0)-oldpool-public.sum(axis=0)+decay.sum(axis=0)+used.sum(axis=0))))
        expense=(.025+cost*gene.sum(axis=1))*live;raw=E+intake-expense;spill=np.maximum(raw-1,0);deficit=np.maximum(-raw,0);E=np.clip(raw,0,1)
        invest=np.zeros(N)
        if arm in ("endogenous","scaffold"):
            er=np.roll(E,-1);el=np.roll(E,1);base=.004*E*live*(E>.2)
            right=base*np.clip(1-er/(E+1e-6),0,1)*(1-m)
            left=base*np.clip(1-el/(E+1e-6),0,1)*(1-np.roll(m,1))
            invest=left+right;E-=invest;m=np.clip(.99*m+8*(right+np.roll(left,-1)),0,1)
        dead=live&((E<=0)|(turn[t]<.002));deathloss=E[dead].sum();E[dead]=0;live[dead]=False;gene[dead]=False
        eligible=np.flatnonzero(live&(E>=.45)&(attempt[t]<.08));vac=~live.copy();births=0
        for i in eligible[np.argsort(rank[t,eligible])]:
            j=(i+(1 if direction[t,i]<.5 else -1))%N;edge=i if direction[t,i]<.5 else j
            if vac[j] and cross[t,i]<perm[edge]:
                E[i]-=.22;E[j]=.20;gene[j]=gene[i]^(mutation[t,j]<.035);live[j]=True;vac[j]=False;births+=1
        err=abs(E.sum()-prev-intake.sum()+expense.sum()+spill.sum()-deficit.sum()+deathloss+invest.sum()+.02*births)
        assert err<1e-8 and pe<1e-9 and pool.min()>=-1e-10
        k=gene.sum(axis=1);n=max(1,int(live.sum()))
        a[t]=[live.mean(),((k==2)&live).sum()/n,((k==1)&live).sum()/n,((k==0)&live).sum()/n,full.sum()/N,E.sum()/n,m.mean(),perm.mean(),m[scaffold].mean(),m[~scaffold].mean(),invest.sum(),births,dead.sum(),err,pe,abs(flow).sum()]
        states[t]=live.astype(np.uint8)*(1+gene[:,0].astype(np.uint8)+2*gene[:,1].astype(np.uint8));energies[t]=E;pools[t]=pool;materials[t]=m;perms[t]=perm
    return a,states,energies,pools,materials,perms,shock
def metrics(a):
    out={}
    for name,sl in (("pre",slice(500,800)),("withdraw",slice(800,1100)),("mid",slice(1800,2100)),("late",slice(3300,3600))):
        out.update({name+"_"+k:float(x) for k,x in zip(COLS,a[sl].mean(axis=0))})
    out.update(extinct=bool(a[-1,0]==0),total_cost=float(a[:,10].sum()),birth_total=int(a[:,11].sum()),death_total=int(a[:,12].sum()))
    return out
def job(s,c,out):
    rows=[]
    for arm in ARMS:
        a,g,e,p,m,perm,shock=run(s,c,arm);f=pathlib.Path(out)/f"{arm}_s{s}_c{c}.npz"
        np.savez_compressed(f,trace=a,states=g,energy=e,pool=p,material=m,perm=perm,shock=shock,columns=np.array(COLS))
        rows.append(dict(seed=s,cost=c,arm=arm,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),**metrics(a)))
    return rows
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",required=True,type=pathlib.Path);a=p.parse_args();a.out.mkdir(exist_ok=True);assert not list(a.out.glob("*.npz"))
    root=pathlib.Path(__file__).resolve().parents[1];start=time.time();commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip();rows=[]
    with cf.ProcessPoolExecutor(max_workers=10) as ex:
        fs={ex.submit(job,s,c,str(a.out)):(s,c) for s in SEEDS for c in COSTS}
        for f in cf.as_completed(fs):rows+=f.result();print(len(rows),"/96",fs[f],flush=True)
    out={}
    for c in COSTS:
        out[str(c)]={}
        for arm in ARMS:
            q=[r for r in rows if r["cost"]==c and r["arm"]==arm];assert len(q)==12
            out[str(c)][arm]={k:float(np.mean([r[k] for r in q])) for k in q[0] if k not in ("seed","cost","arm","sha256")}
    result=dict(commit=commit,seconds=time.time()-start,rows=rows,arms=out);(a.out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False));print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2),flush=True)
if __name__=="__main__":main()
