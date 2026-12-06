"""D26: competing models and matched-energy committed probes."""
import sys,csv,json,time
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from diagnostics.d25 import benchmark as d25
N=12; SEEDS=list(range(400,412)); H=10; STEPS=6000
FORMS=[(True,2),(False,2),(True,3),(False,3)]
REGS=['modulated_decay','gated_hold']
POLICIES=['random','fixed','dopt1','disagree1','disagree10','gate10']
def streams(n,offset=0):
 raw=[];noise=[]
 for seed in SEEDS:
  r,q=[np.random.default_rng(x) for x in np.random.SeedSequence(seed+offset).spawn(2)]
  raw.append(r.normal(size=n));noise.append(q.normal(0,.03,n))
 return np.array(raw).T,np.array(noise).T
class Model:
 def __init__(self,c,degree):
  self.c=c;self.p=d25.powers(degree);self.d=len(self.p);k=2*self.d
  self.w=np.zeros((N,k));self.J=np.zeros_like(self.w);self.s=np.zeros(N)
  self.P=np.broadcast_to(np.eye(k)*100,(N,k,k)).copy();self.loss=np.ones(N)*.01
 def advance(self,f,l,u,y):
  x=d25.basis(f,l,u,self.p);s,a,b,j=d25.transition(self.w,self.s,x,self.c)
  self.s=s;self.J=a[:,None]*self.J+j;e=y-s
  z=np.einsum('nij,nj->ni',self.P,self.J);den=1+np.sum(self.J*z,axis=1)
  dw=z*(e/den)[:,None];self.P-=z[:,:,None]*z[:,None,:]/den[:,None,None]
  self.w+=dw*np.minimum(1,.2/np.maximum(np.linalg.norm(dw,axis=1),1e-30))[:,None]
  self.loss=.995*self.loss+.005*e*e
  return s,a
def library(raw,t):
 # 8 sequences, all exactly 4 energy units per 10 ticks.
 a=np.sqrt(.4);ones=np.ones((N,H))*a
 half=ones.copy();half[:,5:]*=-1
 pulse=np.zeros_like(ones);pulse[:,[0,1,5,6]]=1
 # Independent random binary sequences and their negation; common library across policies.
 iid=np.where(raw[t:t+H].T>=0,a,-a)
 return np.stack([ones,-ones,half,-half,pulse,-pulse,iid,-iid],axis=1)
def choose(models,f,l,lib,policy,rng,t):
 if policy=='random':return rng.integers(0,8,size=N)
 if policy=='fixed':return (rng.integers(0,2,size=N)+ (4 if (t//H)%2 else 0))
 n=1 if policy.endswith('1') else H
 fs=f[:,None].copy();ls=l[:,None].copy()
 ss=[m.s[:,None].copy() for m in models];score=np.zeros((N,8))
 for k in range(n):
  u=lib[:,:,k];fs=.65*fs+.35*u;ls=.93*ls+.07*u
  yp=[];ap=[];info=[]
  for i,m in enumerate(models):
   x=d25.basis(fs,ls,u,m.p)
   ss[i],a,b,j=d25.transition(m.w[:,None,:],ss[i],x,m.c)
   yp.append(ss[i]);ap.append(a)
   if policy=='dopt1':
    g=a[...,None]*m.J[:,None,:]+j
    pg=np.einsum('nij,ncj->nci',m.P,g)
    info.append(np.log1p(np.maximum(np.sum(g*pg,axis=-1),0)))
  if policy=='dopt1':score+=np.mean(info,axis=0)
  elif policy=='gate10':score+=np.var(ap,axis=0)
  else:score+=np.var(yp,axis=0)
 # Random independent tie break, especially at cold start.
 return np.argmax(score+rng.uniform(0,1e-15,score.shape),axis=1)
def selftest():
 r=np.random.default_rng(2);x=r.normal(size=(20,N));lib=library(x,0)
 np.testing.assert_allclose(np.sum(lib**2,axis=-1),4)
 models=[Model(*v) for v in FORMS];s=np.zeros(N)
 for p in POLICIES:
  idx=choose(models,s,s,lib,p,r,0)
  assert idx.shape==(N,) and np.all((idx>=0)&(idx<8))
 d25.selftest()
 print('D26 matched-energy and policy selftest passed',flush=True)
def corr(x,y):
 x=x-x.mean(axis=0);y=y-y.mean(axis=0)
 return np.sum(x*y,axis=0)/np.maximum(np.sqrt(np.sum(x*x,axis=0)*np.sum(y*y,axis=0)),1e-30)
def rollout(models,reg,offset,kind):
 n=800;raw,noise=streams(n,offset);f=l=z=np.zeros(N)
 ss=[np.zeros(N) for m in models];JJ=[np.zeros_like(m.J) for m in models]
 Y=[];Z=[];A=[];pred=[];gates=[];pv=[];av=[]
 for t in range(n):
  u=d25.schedule(kind,t,raw);f=.65*f+.35*u;l=.93*l+.07*u
  z,a0,_=d25.plant(reg,f,l,u,z);yp=[];ap=[];vv=[];aa=[]
  for i,m in enumerate(models):
   x=d25.basis(f,l,u,m.p);ss[i],a,b,j=d25.transition(m.w,ss[i],x,m.c)
   JJ[i]=a[:,None]*JJ[i]+j
   da=a[:,None]*(1-a[:,None]/d25.AMAX)*x
   vv.append(np.maximum(np.einsum('ni,nij,nj->n',JJ[i],m.P,JJ[i]),0))
   aa.append(np.maximum(np.einsum('ni,nij,nj->n',da,m.P[:,:m.d,:m.d],da),0))
   yp.append(ss[i]);ap.append(a)
  Y.append(z+noise[t]);Z.append(z);A.append(a0);pred.append(yp);gates.append(ap);pv.append(vv);av.append(aa)
 return dict(y=np.array(Y),z=np.array(Z),a=np.array(A),pred=np.array(pred),gates=np.array(gates),pv=np.array(pv),av=np.array(av))
def scales(v):
 mu=v['pred'].mean(axis=1);s=np.std(v['pred'],axis=1)
 local=np.sqrt(v['pv'].mean(axis=1))
 return mu,{'constant':np.ones_like(mu),'disagreement':s+.001,'local':local+.001,'combined':np.sqrt(s*s+local*local)+.001}
def calibration(cal):
 mu,sc=scales(cal);err=np.abs(cal['y']-mu)
 return {k:np.quantile(err/v,.9,axis=0,method='higher') for k,v in sc.items()}
def evaluate(models,reg,policy,step,counts,online):
 cal=rollout(models,reg,1000,'white');quant=calibration(cal);rows=[]
 select=np.argmin([m.loss for m in models],axis=0)
 for kind,offset in [('white',2000),('block',3000)]:
  v=rollout(models,reg,offset,kind);mu,sc=scales(v)
  g=v['gates'].mean(axis=1);ge=np.abs(g-v['a']);gs=v['gates'].std(axis=1)
  gl=np.sqrt(v['av'].mean(axis=1))
  member_rmse=np.sqrt(np.mean((v['gates']-v['a'][:,None,:])**2,axis=0))
  err=np.abs(v['z']-mu);obs=np.abs(v['y']-mu)
  cg=corr(gs,ge);cl=corr(gl,ge);cp=corr(sc['disagreement'],err)
  cov=((v['a']>=v['gates'].min(axis=1))&(v['a']<=v['gates'].max(axis=1))).mean(axis=0)
  for i,seed in enumerate(SEEDS):
   r=dict(regime=reg,policy=policy,steps=step,test=kind,seed=seed,
    state_mse=np.mean(err[:,i]**2),gate_rmse=np.sqrt(np.mean(ge[:,i]**2)),
    selected_gate_rmse=member_rmse[select[i],i],oracle_best_gate_rmse=member_rmse[:,i].min(),
    selected_model=int(select[i]),gate_spread_rms=np.sqrt(np.mean(gs[:,i]**2)),
    gate_local_rms=np.sqrt(np.mean(gl[:,i]**2)),gate_range_coverage=cov[i],
    gate_disagree_corr=cg[i],gate_local_corr=cl[i],state_disagree_corr=cp[i],
    online_mse=online[i],input_energy=.4)
   for j in range(4):r['member%d_gate_rmse'%j]=member_rmse[j,i]
   for k,s in sc.items():
    width=s[:,i]*quant[k][i];r[k+'_coverage']=np.mean(obs[:,i]<=width);r[k+'_width']=2*np.mean(width)
   for j in range(8):r['probe%d_fraction'%j]=counts[i,j]/counts[i].sum()
   rows.append(r)
 return rows
def trial(reg,policy):
 raw,noise=streams(STEPS);rng=np.random.default_rng(6789)
 models=[Model(*v) for v in FORMS];f=l=z=np.zeros(N);counts=np.zeros((N,8));online=np.zeros(N);rows=[]
 for t in range(0,STEPS,H):
  lib=library(raw,t);idx=choose(models,f,l,lib,policy,rng,t);counts[np.arange(N),idx]+=1
  seq=lib[np.arange(N),idx]
  for k in range(H):
   u=seq[:,k];f=.65*f+.35*u;l=.93*l+.07*u
   z,a0,b0=d25.plant(reg,f,l,u,z);y=z+noise[t+k]
   preds=[m.advance(f,l,u,y)[0] for m in models]
   online+=(y-np.mean(preds,axis=0))**2
  if t+H in (3000,6000):
   assert all(np.isfinite(m.w).all() and np.isfinite(m.P).all() for m in models)
   rows+=evaluate(models,reg,policy,t+H,counts,online/(t+H))
   print(reg,policy,t+H,'white gate RMSE',np.mean([r['gate_rmse'] for r in rows if r['steps']==t+H and r['test']=='white']),flush=True)
 return rows
def main():
 reg=sys.argv[1];out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False);selftest()
 rows=[];start=time.monotonic()
 for pol in POLICIES:
  rows+=trial(reg,pol)
  with (out/'details.csv').open('w') as f:
   wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
 keys=['regime','policy','steps','test'];summary=[]
 for key in sorted(set(tuple(r[k] for k in keys) for r in rows)):
  rr=[r for r in rows if tuple(r[k] for k in keys)==key]
  summary.append(dict(zip(keys,key),**{k:np.mean([r[k] for r in rr]) for k in rr[0] if k not in keys+['seed','selected_model']}))
 with (out/'summary.csv').open('w') as f:
  wr=csv.DictWriter(f,fieldnames=list(summary[0]));wr.writeheader();wr.writerows(summary)
 (out/'config.json').write_text(json.dumps(dict(regime=reg,seeds=SEEDS,steps=STEPS,horizon=H,forms=FORMS,policies=POLICIES,elapsed_seconds=time.monotonic()-start,numpy=np.__version__),indent=2))
 print('DONE',reg,len(rows),flush=True)
if __name__=='__main__':main()
