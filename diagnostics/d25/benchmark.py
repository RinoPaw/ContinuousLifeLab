"""D25 independent D24 follow-up. Vectorized paired online learners."""
import sys,json,csv,itertools,time
from pathlib import Path
import numpy as np
REGS=('mult_memory','modulated_decay','gated_hold')
N=12
SEEDS=list(range(300,312))
AMAX=.995
def sig(x):return 1/(1+np.exp(-np.clip(x,-35,35)))
def powers(d):
 return np.array([(i,j,k) for i in range(d+1) for j in range(d+1-i) for k in range(d+1-i-j)])
def basis(f,l,u,p):
 return f[...,None]**p[:,0]*l[...,None]**p[:,1]*u[...,None]**p[:,2]
def plant(reg,f,l,u,s):
 if reg==REGS[0]: a=np.full_like(s,.88);b=.45*l*u
 elif reg==REGS[1]:a=.25+.68*sig(5*l);b=.25*f
 else:
  g=sig(16*(f-.15));a=.12+.84*g;b=(1-g)*.65*l
 return a*s+b,a,b
def transition(w,s,x,c):
 d=x.shape[-1];a=AMAX*sig(np.sum(w[...,:d]*x,axis=-1));q=np.sum(w[...,d:]*x,axis=-1)
 da=(a*(1-a/AMAX))[...,None]*x
 b=(1-a)*q if c else q
 j=np.concatenate([(s-q if c else s)[...,None]*da,(1-a)[...,None]*x if c else x],axis=-1)
 return a*s+b,a,b,j
def streams(n,offset=0):
 us=[];ns=[]
 for seed in SEEDS:
  r,q=[np.random.default_rng(x) for x in np.random.SeedSequence(seed+offset).spawn(2)]
  us.append(r.normal(size=n));ns.append(q.normal(0,.03,n))
 return np.array(us).T,np.array(ns).T
def schedule(kind,t,raw):
 if kind=='white':return np.clip(.65*raw[t],-1,1)
 if kind=='iid':return np.where(raw[t]>=0,np.sqrt(.4),-np.sqrt(.4))
 if kind=='block':return np.where(raw[t//24]>=0,np.sqrt(.4),-np.sqrt(.4))
 if kind=='pulse':return np.where(t%5<2,np.where(raw[t]>=0,1.,-1.),0.)
 if kind=='sweep':
  # repeating chirp, same signal for each seed with paired phase
  q=t%240;phase=2*np.pi*(.005*q+.0005*q*q)
  return np.sqrt(.8)*np.sin(phase+raw[0])
 raise ValueError(kind)
def frozen(w,p,c,reg,kind='white',n=800):
 raw,_=streams(n,2000);f=l=s=z=np.zeros(N);vals=[]
 for t in range(n):
  u=schedule(kind,t,raw);f=.65*f+.35*u;l=.93*l+.07*u
  z,a,b=plant(reg,f,l,u,z);s,ah,bh,_=transition(w,s,basis(f,l,u,p),c)
  vals.append(np.stack([(s-z)**2,(ah-a)**2,(bh-b)**2],axis=1))
 m=np.mean(vals,axis=0);return np.column_stack([m[:,0],np.sqrt(m[:,1:])])
def selftest():
 rng=np.random.default_rng(2);p=powers(2);w=rng.normal(0,.2,(N,2*len(p)))
 x=basis(rng.normal(size=N),rng.normal(size=N),rng.normal(size=N),p);s=rng.normal(size=N)
 for c in (True,False):
  _,_,_,j=transition(w,s,x,c)
  h=np.eye(w.shape[1])*1e-6
  fd=np.stack([(transition(w+v,s,x,c)[0]-transition(w-v,s,x,c)[0])/2e-6 for v in h],axis=1)
  np.testing.assert_allclose(j,fd,atol=1e-8,rtol=1e-5)
 print('selftest passed',flush=True)
def trial(reg,c,degree,kind,checkpoints):
 p=powers(degree);d=len(p);k=2*d;n=max(checkpoints)
 raw,noise=streams(n);f=l=s=z=np.zeros(N);w=J=np.zeros((N,k))
 P=np.broadcast_to(np.eye(k)*100,(N,k,k)).copy()
 sums=np.zeros((N,7));results=[];prev=0
 active=kind in ('dopt','gate')
 for t in range(n):
  if active:
   scores=[];amp=np.sqrt(.4)
   for sign in (-1,1):
    u=np.full(N,sign*amp);x=basis(.65*f+.35*u,.93*l+.07*u,u,p)
    _,a,_,j=transition(w,s,x,c);g=a[:,None]*J+j
    v=np.einsum('nij,nj->ni',P,g);den=1+np.sum(g*v,axis=1)
    if kind=='dopt':score=np.log(den)
    else:score=np.sum(v[:,:d]**2,axis=1)/den
    scores.append(score)
   u=np.where(scores[1]>scores[0],amp,-amp)
  else:u=schedule(kind,t,raw)
  f=.65*f+.35*u;l=.93*l+.07*u;x=basis(f,l,u,p)
  z,a0,b0=plant(reg,f,l,u,z);y=z+noise[t]
  s,a,b,j=transition(w,s,x,c);J=a[:,None]*J+j;e=y-s
  v=np.einsum('nij,nj->ni',P,J);den=1+np.sum(J*v,axis=1)
  dw=v*(e/den)[:,None];P-=v[:,:,None]*v[:,None,:]/den[:,None,None]
  norm=np.linalg.norm(dw,axis=1);w=w+dw*np.minimum(1,.2/np.maximum(norm,1e-30))[:,None]
  sums+=np.stack([e*e,(a-a0)**2,(b-b0)**2,u*u,a0,a0*a0,a>.99],axis=1)
  if t+1 in checkpoints:
   if not np.isfinite(w).all() or not np.isfinite(P).all():raise FloatingPointError((reg,c,degree,kind))
   m=sums/(t+1-prev);fm=frozen(w,p,c,reg);stress=frozen(w,p,c,reg,'block')
   eig=np.linalg.eigvalsh(P);ratio=eig[:,-1]/np.maximum(eig[:,0],1e-30)
   for i,seed in enumerate(SEEDS):
    results.append(dict(regime=reg,parameterization='coupled' if c else 'decoupled',degree=degree,policy=kind,steps=t+1,seed=seed,online_mse=m[i,0],online_a_rmse=np.sqrt(m[i,1]),online_b_rmse=np.sqrt(m[i,2]),input_energy=m[i,3],true_gate_sd=np.sqrt(max(0,m[i,5]-m[i,4]**2)),saturation=m[i,6],frozen_mse=fm[i,0],frozen_a_rmse=fm[i,1],frozen_b_rmse=fm[i,2],block_mse=stress[i,0],block_a_rmse=stress[i,1],P_condition=ratio[i],gate_uncertainty=np.trace(P[i,:d,:d]),write_uncertainty=np.trace(P[i,d:,d:])))
   sums.fill(0);prev=t+1
   print(reg,c,degree,kind,t+1,'gate RMSE',fm[:,1].mean(),flush=True)
 return results
def main():
 stage=sys.argv[1];out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False);selftest()
 if stage=='length':
  cases=[(r,c,2,'white',[2400,12000,60000]) for r in REGS for c in (True,False)]
 elif stage=='basis':
  cases=[(r,c,d,'white',[12000]) for r in REGS[1:] for c in (True,False) for d in (3,4)]
 elif stage=='excite':
  cases=[(r,c,2,k,[12000]) for r in REGS[1:] for c in (True,False) for k in ('iid','block','pulse','sweep','dopt','gate')]
 else:raise ValueError(stage)
 rows=[];start=time.monotonic()
 for case in cases:
  rows.extend(trial(*case))
  with (out/'details.csv').open('w') as f:
   wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
 summary=[]
 keys=['regime','parameterization','degree','policy','steps']
 for key in sorted(set(tuple(r[k] for k in keys) for r in rows)):
  rr=[r for r in rows if tuple(r[k] for k in keys)==key]
  summary.append(dict(zip(keys,key),**{k:np.mean([r[k] for r in rr]) for k in rr[0] if k not in keys+['seed']}))
 with (out/'summary.csv').open('w') as f:
  wr=csv.DictWriter(f,fieldnames=list(summary[0]));wr.writeheader();wr.writerows(summary)
 (out/'config.json').write_text(json.dumps(dict(stage=stage,seeds=SEEDS,prior_covariance=100,update_norm_cap=.2,gate_max=AMAX,elapsed_seconds=time.monotonic()-start,numpy=np.__version__,cases=cases),indent=2))
 print('DONE',stage,len(rows),flush=True)
if __name__=='__main__':main()
