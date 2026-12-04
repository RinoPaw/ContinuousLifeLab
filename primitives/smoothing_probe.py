"""Frozen, training-matched lag-4 inference for smoother-trained checkpoints."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np,json
from pathlib import Path
from collections import deque
from online_credit import rng,advance,predict,correct

class Filter:
    def __init__(self,w,C,z):self.w=w;self.C=C;self.z=z;self.buf=deque(maxlen=4)
    def step(self,a,o,m):
        W,U=self.w;C=self.C;old=self.z.copy();prior=predict(self.w,old,a);z=correct(prior,o,np.full(len(old),m),C,'local')
        self.buf.append((old,a,o,m,z))
        if m:
            b=list(self.buf);z0=b[0][0];aa=np.stack([q[1] for q in b]);obs=np.stack([q[2] for q in b]);mask=np.array([q[3] for q in b]);z=np.stack([q[4] for q in b]);
            for _ in range(5):
                prev=np.concatenate((z0[None],z[:-1]),axis=0);f=np.tanh(prev);g=f*(1+U[aa]);e=z-g@W.T;dz=e.copy();dz[:-1]-=(e[1:]@W)*(1+U[aa[1:]])*(1-f[1:]**2);z-=.15*dz;z[mask]+=(obs[mask]-z[mask]@C.T)@C
            self.buf.clear()
            for i,q in enumerate(b):self.buf.append((q[0] if i==0 else z[i-1],q[1],q[2],q[3],z[i]))
            self.z=z[-1]
        else:self.z=z
        return self.z

def assess(w,C,world,seed):
    r=rng(seed,303);n=512
    if world=='polarity':
        out={}
        for gap in (0,4,12):
            rr=rng(seed,303);n2=n//2
            theta=rr.uniform(-np.pi,np.pi,n2);s=np.repeat(np.stack((np.cos(theta),np.sin(theta)),axis=-1),2,axis=0);h=np.tile([-1,1],n2)
            initial,_=advance(s,-h,np.full(n,2),world);f=Filter(w,C,initial@C);z=f.step(np.full(n,2),s,True)
            for t in range(gap):
                a=np.repeat(rr.integers(0,2,n2),2);s,h=advance(s,h,a,world);z=f.step(a,s,t%2==1 or t==gap-1)
            p=predict(w,z,np.full(n,2))@C.T;y,_=advance(s,h,np.full(n,2),world);v=(p*np.stack((-s[:,1],s[:,0]),-1)).sum(1);out[f'mse_g{gap}']=float(np.mean((p-y)**2));out[f'acc_g{gap}']=float(np.mean(np.where(v>=0,1,-1)==h))
            if gap==4:s4,h4,z4=s.copy(),h.copy(),z.copy()
        s,h,z=s4,h4,z4
    else:
        theta=r.uniform(-np.pi,np.pi,n);s=np.stack((np.cos(theta),np.sin(theta)),-1);h=r.uniform(-.35,.35,n);f=Filter(w,C,s@C)
        for t in range(16):
            a=r.integers(3,size=n);s,h=advance(s,h,a,world);z=f.step(a,s,t%4!=2)
        a=np.ones(n,int);y,_=advance(s,h,a,world);p=predict(w,z,a)@C.T;feat=np.column_stack((z,z*s[:,0,None],z*s[:,1,None],np.ones(n)));k=n//2;coef=np.linalg.solve(feat[:k].T@feat[:k]+.01*np.eye(feat.shape[1]),feat[:k].T@h[:k]);out={'velocity_r2':float(1-np.mean((feat[k:]@coef-h[k:])**2)/np.var(h[k:])), 'one_step_mse':float(np.mean((p-y)**2))}
    p=z.copy();y=s.copy();hh=h.copy()
    for t in range(1,9):
        a=r.integers(3,size=n);p=predict(w,p,a);y,hh=advance(y,hh,a,world)
        if t in (1,2,4,8):out[f'roll{t}']=float(np.mean((p@C.T-y)**2))
    return out

rows=[]
for p in sorted(Path('validation').glob('*_smooth_*.npz')):
    d=np.load(p);world,_,ss=p.stem.split('_');seed=int(ss[1:]);q=assess([d['W'],d['U']],d['C'],world,seed);rows.append(dict(world=world,seed=seed,**q));print(p.stem,q)
Path('smoothing_matched_probe.json').write_text(json.dumps(rows,indent=2))
for w in ('polarity','momentum'):
    rr=[x for x in rows if x['world']==w];print(w,'mean', {k:float(np.mean([x[k] for x in rr])) for k in rr[0] if k not in ('world','seed')})
