"""Continuous unannounced A/B/A dynamics with matched shared warmup.
No phase labels in learner. Fixed event schedule, age/credit pruning controls.
Diagnostic histories evaluate both rules using frozen weights, no training labels.
"""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1";os.environ["OMP_NUM_THREADS"]="1"
import argparse,copy,json,time
from pathlib import Path
import numpy as np
from online_credit import N,A,P,step,rng,sensitivity,advance,predict,correct,probe
from factor_credit import config,Exact
from develop_credit import remap,rewire,K,WINDOW
MODES=("fixed","random","temporal","age","protected")
WARM=48000;PHASE=24000;TOTAL=WARM+2*PHASE;INTERVAL=2000
EVENTS=tuple(range(WARM+INTERVAL,TOTAL,INTERVAL))
def trans(s,h,a,world,rule):
    if rule==0:return advance(s,h,a,world)
    if world=="polarity":
        a=np.where(a<2,1-a,a)
    else:a=2-a
    return advance(s,h,a,world)
def stream(seed,world):
    r=rng(seed,202)
    a=r.integers(A,size=TOTAL);theta=r.uniform(-np.pi,np.pi);s=np.array([np.cos(theta),np.sin(theta)])
    h=r.choice([-1.,1.]) if world=="polarity" else r.uniform(-.3,.3)
    ys=[s.copy()]
    for t,aa in enumerate(a):
        s,h=trans(s,h,aa,world,int(WARM<=t<WARM+PHASE));ys.append(s.copy())
    y=np.array(ys);o=y+r.normal(0,.03,y.shape);mask=np.ones(TOTAL+1,bool);i=5
    while i<=TOTAL:
        i+=int(r.integers(5,10));n=int(r.integers(1,5));mask[i:i+n]=False;i+=n
    return a,np.where(mask[:,None],o,0).astype("f"),mask,y
def frozen_probe(w,C,world,seed,rule):
    if rule==0:return probe(w,C,world,seed)
    r=rng(seed,303);n=512
    if world=="polarity":
        def history(gap):
            rr=rng(seed,303);theta=rr.uniform(-np.pi,np.pi,n//2);s=np.repeat(np.stack((np.cos(theta),np.sin(theta)),axis=-1),2,axis=0)
            h=np.tile([-1.,1.],n//2);prev,_=trans(s,-h,np.full(n,2),world,rule)
            z=correct(predict(w,prev@C,np.full(n,2)),s,np.ones(n,bool),C,"local")
            for k in range(gap):
                a=np.repeat(rr.integers(0,2,n//2),2);s,h=trans(s,h,a,world,rule)
                z=correct(predict(w,z,a),s,np.full(n,k%2==1 or k==gap-1),C,"local")
            return s,h,z
        out={}
        for gap in (0,4,12):
            s,h,z=history(gap);p=predict(w,z,np.full(n,2))@C.T;y,_=trans(s,h,np.full(n,2),world,rule)
            v=(p*np.stack((-s[:,1],s[:,0]),-1)).sum(1)
            out[f"mse_g{gap}"]=float(np.mean((p-y)**2));out[f"acc_g{gap}"]=float(np.mean(np.where(v>=0,1,-1)==h))
        s,h,z=history(4)
    else:
        theta=r.uniform(-np.pi,np.pi,n);s=np.stack((np.cos(theta),np.sin(theta)),-1);h=r.uniform(-.35,.35,n);z=s@C
        for t in range(16):
            a=r.integers(A,size=n);s,h=trans(s,h,a,world,rule)
            z=correct(predict(w,z,a),s,np.full(n,t%4!=2),C,"local")
        out={}
    p=z.copy();y=s.copy();hh=h.copy()
    for t in range(1,9):
        a=r.integers(A,size=n);p=predict(w,p,a);y,hh=trans(y,hh,a,world,rule)
        if t in (1,2,4,8):out[f"roll{t}"]=float(np.mean((p@C.T-y)**2))
    return out
def prune_grow(W,mask,mode,score,importance,age,c,r):
    if mode in ("random","temporal"):
        return rewire(W,mask,"random" if mode=="random" else "temporal",score,r)
    ar=np.zeros_like(W);ar[c.i,c.j]=age[:c.E]
    mag=np.abs(W);scale=max(float(np.median(mag[mask])),1e-8)
    rank=mag/scale+ar/(ar+4000.)
    if mode=="protected":
        scale=max(float(np.median(importance[mask])),1e-12)
        rank+=importance/scale
    rank=np.where(mask,rank,np.inf);weak=np.argmin(rank,axis=1)
    rows=np.argsort(rank[np.arange(N),weak],kind="stable")[:K];old=mask.copy();drop=[];grow=[]
    for i in rows:
        j=weak[i];cand=np.flatnonzero(~old[i]);k=int(cand[np.argmax(np.abs(score[i,cand]))])
        drop.append(int(i*N+j));grow.append(int(i*N+k))
        mask[i,j]=False;mask[i,k]=True;W[i,j]=W[i,k]=0.
    assert mask.sum()==128 and np.all(mask.sum(1)==4) and np.all(W[~mask]==0)
    return drop,grow
class Learner:
    def __init__(self,seed):
        self.w,self.C,self.mask=config(seed,"sparse_global");self.c=Exact(self.mask,self.C)
        self.mm=np.zeros(self.c.P,"f");self.vv=self.mm.copy();self.age=np.zeros(self.c.P,np.int32)
        self.importance=np.zeros((N,N),"d");self.z=None;self.num=0;self.r=rng(seed,912)
        self.Svirtual=None;self.score=np.zeros((N,N),"d");self.count=0;self.logs=[];self.Amask=None
    def tick(self,t,a,o,visible,mode):
        old=self.z;self.z,p,f,g,e=step(self.w,self.C,old,a,o,visible);c=self.c
        grad=c.next(self.w,self.C,old,a,f,g,e,visible)
        if mode in ("temporal","age","protected") and t+WINDOW-1 in EVENTS:
            self.Svirtual=np.zeros((N,P),"f");self.score.fill(0);self.count=0
        if self.Svirtual is not None:
            D=sensitivity(self.w,old,a,self.Svirtual)
            if visible:self.score+=((self.C.T@e)@D)[:N*N].reshape(N,N);self.count+=1
            self.Svirtual=D-self.C.T@(self.C@D) if visible else D
        if not np.isfinite(grad).all() or not np.isfinite(self.z).all() or not np.isfinite(c.S).all():raise FloatingPointError(t)
        if visible:
            self.num+=1;grad/=max(1.,float(np.linalg.norm(grad.astype("d"))))
            self.mm=.9*self.mm+.1*grad;self.vv=.999*self.vv+.001*grad*grad;self.age+=1
            d=.001*(self.mm/(1-np.power(.9,self.age)))/(np.sqrt(self.vv/(1-np.power(.999,self.age)))+1e-8)
            # Positive first-order improvement EMA; no task reset or boundary information.
            self.importance[c.i,c.j]=.99995*self.importance[c.i,c.j]+.00005*np.maximum(0.,grad[:c.E]*d[:c.E])
            self.w[0][c.i,c.j]-=d[:c.E];self.w[1]-=d[c.E:].reshape(A,N)
        if mode!="fixed" and t in EVENTS:
            drop,grow=prune_grow(self.w[0],self.mask,mode,self.score,self.importance,self.age,c,self.r)
            self.importance.ravel()[drop+grow]=0.
            self.c,self.mm,self.vv,self.age=remap(c,self.mask,self.C,self.mm,self.vv,self.age)
            self.logs.append(dict(tick=t,drop=drop,grow=grow,overlap_A=int((self.mask&self.Amask).sum()),samples=self.count))
            self.Svirtual=None
        return p@self.C.T
    def check(self,world,seed):
        return dict(A=frozen_probe(self.w,self.C,world,seed,0),B=frozen_probe(self.w,self.C,world,seed,1))
def run(seed,world,out):
    a,o,m,y=stream(seed,world);base=Learner(seed);base.z=o[0]@base.C;checks={"0":base.check(world,seed)};losses={};loss=0.
    start=time.perf_counter()
    for t in range(1,WARM+1):
        p=base.tick(t,a[t-1],o[t],m[t],"fixed");loss+=float(np.mean((p-y[t])**2))
        if t%INTERVAL==0:checks[str(t)]=base.check(world,seed);losses[str(t)]=loss/INTERVAL;loss=0.
    base.Amask=base.mask.copy();out.mkdir(exist_ok=True,parents=True)
    print(world,seed,"A complete",checks[str(WARM)]["A"]["roll8"],flush=True)
    for mode in MODES:
        key=f"{world}_{mode}_s{seed}";path=out/(key+".json")
        if path.exists():continue
        b=copy.deepcopy(base);q=copy.deepcopy(checks);online=losses.copy();loss=0.;failure=None;now=time.perf_counter()
        try:
            for t in range(WARM+1,TOTAL+1):
                p=b.tick(t,a[t-1],o[t],m[t],mode);loss+=float(np.mean((p-y[t])**2))
                if t%INTERVAL==0:q[str(t)]=b.check(world,seed);online[str(t)]=loss/INTERVAL;loss=0.
        except FloatingPointError:failure=t
        row=dict(seed=seed,world=world,mode=mode,steps=TOTAL,completed=t,failure=failure,observed=b.num,seconds=time.perf_counter()-now,warm_seconds=now-start,checkpoints=q,online_clean_mse=online,events=b.logs,overlap_A=int((b.mask&b.Amask).sum()))
        path.write_text(json.dumps(row,indent=2,allow_nan=False));np.savez_compressed(out/(key+".npz"),W=b.w[0],U=b.w[1],C=b.C,mask=b.mask,importance=b.importance)
        print(key,"failure",failure,"Aend/Bend old/Bend new/A'end",*[round(q.get(str(t0),{}).get(k,{}).get("acc_g12" if world=="polarity" else "roll8",-1),5) for t0,k in ((WARM,"A"),(WARM+PHASE,"A"),(WARM+PHASE,"B"),(TOTAL,"A"))],"overlap",row["overlap_A"],"seconds",round(row["seconds"],2),flush=True)
def selftest():
    b=Learner(3);b.z=np.array([1.,0.])@b.C
    s=np.array([1.,0.]);h=1.;_,u=trans(s,h,0,"polarity",0);_,v=trans(s,h,0,"polarity",1);assert u==1 and v==-1
    for rule in (0,1):
        for world in ("polarity","momentum"):assert np.isfinite(frozen_probe(b.w,b.C,world,3,rule)["roll8"])
    b.Amask=b.mask.copy();b.age.fill(5000);b.importance[b.mask]=1.;old=b.mask.copy();d,g=prune_grow(b.w[0],b.mask,"protected",np.arange(N*N).reshape(N,N),b.importance,b.age,b.c,b.r)
    assert len(d)==K and len(g)==K and (old&b.mask).sum()==128-K
    print("PASS rule mapping, frozen probes, protected exact-degree rewiring")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--seed",type=int,default=3);p.add_argument("--world",choices=["polarity","momentum"],default="polarity");p.add_argument("--out",default="continual_rewire");p.add_argument("--selftest",action="store_true");a=p.parse_args()
    selftest() if a.selftest else run(a.seed,a.world,Path(a.out))
