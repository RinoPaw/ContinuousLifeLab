"""Active sensing with known HMM. Actual Gaussian filtering; categorical observation planning."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
from itertools import product
from pathlib import Path
import argparse,json,csv
from bayes_context import ST,matrices,hmm_advance
MODES=('random','periodic','greedy','mpc2','commit2','mpc3')
COST=np.array([.01,.02,.08]); HAZARD=1/64; OBS=.735
TARGET=np.eye(4)[(ST[:,1]>0).astype(int)*2+ST[:,2]]
def operators(H):
    M=matrices(HAZARD);em=np.array([OBS*(ST[:,0]==k) for k in range(4)]+[np.full(16,1-OBS)])
    seq=np.array(list(product(range(3),repeat=H)));ops=[]
    for aa in seq:
        branches=[np.eye(16)]
        for a in aa:branches=[(b@M[a])*e[None,:] for b in branches for e in em]
        ops.append(np.stack([b@TARGET for b in branches if np.any(b)]))
    n=max(len(o) for o in ops)
    ops=[np.pad(o,((0,n-len(o)),(0,0),(0,0))) for o in ops]
    return seq,np.array(ops).transpose(2,0,1,3).reshape(16,-1),n
def ent(x):return -np.sum(x*np.log(np.maximum(x,1e-300)),axis=-1)
def decide(p,plan,tie,whole=False):
    seq,op,branches=plan;n=len(p);x=(p@op).reshape(n,len(seq),branches,4);mass=x.sum(-1)
    pc=x.reshape(n,len(seq),branches,2,2).sum(-2);pm=x.reshape(n,len(seq),branches,2,2).sum(-1)
    ec=(ent(pc)-ent(mass[...,None])).sum(-1);em=(ent(pm)-ent(mass[...,None])).sum(-1)
    score=ec+.25*em+.3*COST[seq].sum(1)[None,:]
    best=seq[np.argmin(score+1e-10*tie[:,seq[:,0]],axis=1)]
    return best if whole else best[:,0]
def stream(seed,n,T):
    r=np.random.default_rng(seed);theta=r.uniform(-np.pi,np.pi,n);m=r.choice([-1,1],n);c=r.integers(2,size=n);sw=r.random((T,n))<HAZARD;noise=r.normal(0,.03,(T,n,2));rand=r.integers(3,size=(T,n));tie=r.random((T,n,3));mask=np.ones((T,n),bool)
    for j in range(n):
        t=5
        while t<T:
            t+=r.integers(5,10);k=r.integers(1,5);mask[t:t+k,j]=False;t+=k
    return theta,m,c,sw,noise,rand,tie,mask
def run(seed,mode,n,T):
    theta,m,c,sw,noise,rand,tie,mask=stream(seed,n,T);k=np.zeros(n,int);ang=theta[:,None]+ST[:,0]*np.pi/2;pos=np.stack((np.cos(ang),np.sin(ang)),2);p=np.broadcast_to((ST[:,0]==0)/4.,(n,16)).copy();M=matrices(HAZARD)
    plan=operators(1 if mode=='greedy' else 3 if mode=='mpc3' else 2) if mode in ('greedy','mpc2','commit2','mpc3') else None
    hist=[];counts=np.zeros(3,int);ages=np.zeros(n,int);acc_age=np.zeros(4);n_age=np.zeros(4);prev_a=np.full(n,-1)
    for t in range(T):
        if mode=='commit2':
            if t%2==0:chosen=decide(p,plan,tie[t],whole=True)
            a=chosen[:,t%2]
        else:a=rand[t] if mode=='random' else np.full(n,2 if t%2==0 else 0) if mode=='periodic' else decide(p,plan,tie[t])
        counts+=np.bincount(a,minlength=3)
        c^=sw[t];ages=np.where(sw[t],1,ages+1);aa=np.where((c==1)&(a<2),1-a,a);k=(k+np.where(aa==2,m,0))%4;m=np.where(aa==1,-m,m)
        true=np.stack((np.cos(theta+k*np.pi/2),np.sin(theta+k*np.pi/2)),1);o=true+noise[t];prior=hmm_advance(p,a,M);y=np.einsum('bi,bid->bd',prior,pos);err=np.mean((y-true)**2,1)
        ll=-np.sum((pos-o[:,None,:])**2,2)/(2*.03**2);ll[~mask[t]]=0.;lp=np.log(np.maximum(prior,1e-300))+ll;lp-=lp.max(1,keepdims=True);p=np.exp(lp);p/=p.sum(1,keepdims=True)
        cp=p[:,ST[:,2]==1].sum(1);mp=p[:,ST[:,1]==1].sum(1);ok=(cp>=.5)==c
        hist.append([ok.mean(),((mp>=.5)==(m==1)).mean(),np.mean(np.maximum(cp,1-cp)>.9),np.mean((cp-c)**2),err.mean(),ent(np.stack((cp,1-cp),1)).mean(),np.mean((prev_a>=0)&(prev_a<2)&(a==2))]);prev_a=a
        for i,(lo,hi) in enumerate(((1,4),(5,8),(9,16),(17,32))):
            use=(ages>=lo)&(ages<=hi);acc_age[i]+=ok[use].sum();n_age[i]+=use.sum()
    mean=np.mean(hist,axis=0);out=dict(seed=seed,mode=mode,n=n,steps=T,context_acc=mean[0],polarity_acc=mean[1],confidence90=mean[2],brier=mean[3],mse=mean[4],entropy=mean[5],probe_pair_rate=mean[6],cost=float(counts@COST/(n*T)),hold=float(counts[0]/(n*T)),flip=float(counts[1]/(n*T)),move=float(counts[2]/(n*T)))
    for i,label in enumerate(('age1_4','age5_8','age9_16','age17_32')):out[label]=acc_age[i]/n_age[i]
    return out
def selftest():
    for H in (1,2,3):
        seq,ops,B=operators(H);assert np.allclose(ops.reshape(16,len(seq),B,4).sum((2,3)),1)
    M=matrices(0);p=np.zeros((1,16));p[0,(ST[:,0]==0)&(ST[:,1]==1)]=.5
    q=hmm_advance(p,np.array([0]),M);q=hmm_advance(q,np.array([2]),M);assert np.count_nonzero(q)==2 and len(set(ST[q[0]>0,0]))==2
    print('PASS probability mass and two-step discrimination')
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--selftest',action='store_true');ap.add_argument('--out',default='active_report');ap.add_argument('--seeds',default='3,4,5,6,7');ap.add_argument('--modes',default=','.join(MODES));ap.add_argument('--n',type=int,default=128);ap.add_argument('--steps',type=int,default=256);a=ap.parse_args();selftest()
    if not a.selftest:
        out=Path(a.out);out.mkdir(exist_ok=True)
        rows=[json.loads(p.read_text()) for p in sorted(out.glob("run_*.json")) if json.loads(p.read_text())["n"]==a.n and json.loads(p.read_text())["steps"]==a.steps]
        seen={(r["seed"],r["mode"]) for r in rows}
        for seed in map(int,a.seeds.split(",")):
            for mode in a.modes.split(","):
                if (seed,mode) in seen:continue
                q=run(seed,mode,a.n,a.steps);rows.append(q);(out/f"run_{mode}_{seed}.json").write_text(json.dumps(q,indent=2));print(json.dumps(q),flush=True)
        with (out/'runs.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
        summary=[dict(mode=m,seeds=sum(r["mode"]==m for r in rows),**{k:float(np.mean([r[k] for r in rows if r['mode']==m])) for k in rows[0] if k not in ('mode','seed')}) for m in MODES if any(r["mode"]==m for r in rows)];(out/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
