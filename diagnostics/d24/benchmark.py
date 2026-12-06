import numpy as np
import csv,json,sys
from pathlib import Path
D=10; Amax=.995
REGS=['mult_memory','modulated_decay','gated_hold']
MODES=['coupled_gd','decoupled_gd','coupled_gn','decoupled_gn']
def sig(z): return 1/(1+np.exp(-np.clip(z,-35,35)))
def data(reg,seed,n):
 r,q=[np.random.default_rng(x) for x in np.random.SeedSequence(seed).spawn(2)]
 u=np.clip(r.normal(0,.65,n),-1,1); noise=q.normal(0,.03,n)
 f=l=s=0.; X=[]; A=[]; B=[]; S=[0.]
 for x in u:
  f=.65*f+.35*x; l=.93*l+.07*x
  p=[1,f,l,x,f*f,l*l,x*x,f*l,f*x,l*x]
  if reg==REGS[0]: a,b=.88,.45*l*x
  elif reg==REGS[1]: a,b=.25+.68*sig(5*l),.25*f
  else:
   g=sig(16*(f-.15)); a,b=.12+.84*g,(1-g)*.65*l
  s=a*s+b; X.append(p); A.append(a); B.append(b); S.append(s)
 return np.array(X),np.array(S[1:])+noise,np.array(A),np.array(B),np.array(S)
def trans(w,s,p,c):
 a=Amax*sig(w[:D]@p); q=w[D:]@p
 b=(1-a)*q if c else q
 j=np.r_[(s-q if c else s)*a*(1-a/Amax)*p,(1-a)*p if c else p]
 return a*s+b,a,b,j
def selftest():
 X,*_=data(REGS[2],4,20)
 w=np.random.default_rng(2).normal(0,.2,2*D)
 for c in [True,False]:
  def f(w):
   s=0.; j=np.zeros(2*D)
   for p in X:
    s,a,b,g=trans(w,s,p,c); j=a*j+g
   return s,j
  _,j=f(w); h=np.eye(2*D)*1e-6
  np.testing.assert_allclose(j,[(f(w+x)[0]-f(w-x)[0])/2e-6 for x in h],atol=1e-8,rtol=1e-5)
 X,y,a,b,s=data(REGS[0],3,2000)
 assert abs(np.corrcoef(X[:,3],y-s[1:])[0,1])<.1
 assert np.allclose(s[1:],a*s[:-1]+b)
 print('selftest passed',flush=True)
def frozen(w,c,ds):
 X,y,A,B,S=ds; s=0.; r=[]
 for p,st,a0,b0 in zip(X,S[1:],A,B):
  s,a,b,_=trans(w,s,p,c); r.append([(s-st)**2,(a-a0)**2,(b-b0)**2])
 v=np.mean(r,axis=0);return v[0],np.sqrt(v[1]),np.sqrt(v[2])
def run(mode,hp,ds,test):
 c=mode.startswith('coupled'); gn=mode.endswith('gn')
 X,Y,A,B,S=ds; n=len(Y)
 w=np.zeros(2*D); J=np.zeros(2*D); s=0.; P=np.eye(2*D)*hp if gn else None
 info=np.zeros((2*D,2*D)); rows=[]; grad=[]; clipped=0
 for t,(p,y) in enumerate(zip(X,Y)):
  s,a,b,j=trans(w,s,p,c); J=a*J+j; e=y-s
  if t>=n//2:
   rows.append([e*e,(a-A[t])**2,(b-B[t])**2,a]); info+=np.outer(J,J)
   grad.append([np.linalg.norm(J[:D]),np.linalg.norm(J[D:])])
  if gn:
   z=P@J; den=1+J@z; dw=z/den*e
   P-=np.outer(z,z)/den; P=(P+P.T)*.5
  else: dw=hp*e*J
  norm=np.linalg.norm(dw)
  if norm>.2: dw*=.2/norm; clipped+=1
  w+=dw
  if not np.isfinite(w).all() or not np.isfinite(s): raise FloatingPointError(mode)
 r=np.array(rows); sv=np.linalg.svd(info/len(rows),compute_uv=False); g=np.mean(grad,axis=0)
 fm,fa,fb=frozen(w,c,test)
 return dict(mse=r[:,0].mean(),a_rmse=np.sqrt(r[:,1].mean()),b_rmse=np.sqrt(r[:,2].mean()),a_mean=r[:,3].mean(),a_sd=r[:,3].std(),true_a_sd=A[n//2:].std(),sat=np.mean(r[:,3]>.99),j_gate=g[0],j_write=g[1],info_rank=int(np.sum(sv>sv[0]*1e-8)),info_cond=sv[0]/max(sv[-1],1e-30),update_clip=clipped/n,frozen_mse=fm,frozen_a_rmse=fa,frozen_b_rmse=fb)
def capacity(reg,c):
 X,_,_,_,S=data(reg,500,1600); old=S[:-1]; target=S[1:]
 def fit(theta):
  a=Amax*sig(X@theta); design=X*(1-a[:,None]) if c else X
  b=np.linalg.lstsq(design,target-a*old,rcond=1e-10)[0]
  return target-a*old-design@b,b
 best=None
 for theta in (np.zeros(D),np.r_[2.,np.zeros(D-1)],np.r_[-2.,np.zeros(D-1)]):
  for _ in range(25):
   e,b=fit(theta); jac=np.column_stack([(fit(theta+np.eye(D)[i]*1e-4)[0]-e)/1e-4 for i in range(D)])
   step=np.linalg.lstsq(np.vstack([jac,np.eye(D)*.001]),np.r_[-e,np.zeros(D)],rcond=1e-9)[0]
   for k in (1,.5,.25,.1,.03):
    cand=theta+k*step
    if np.mean(fit(cand)[0]**2)<np.mean(e**2):
     theta=cand;break
   else: break
  e,b=fit(theta); score=np.mean(e**2)
  if best is None or score<best[0]: best=(score,np.r_[theta,b])
 fm,fa,fb=frozen(best[1],c,data(reg,2500,800))
 return dict(regime=reg,parameterization='coupled' if c else 'decoupled',oracle_train_mse=best[0],frozen_mse=fm,frozen_a_rmse=fa,frozen_b_rmse=fb)
def main():
 out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False);selftest()
 val=[];test=[];chosen={}
 grid={'gd':[.01,.05,.2],'gn':[1.,10.,100.]}
 for m in MODES:
  scores={}
  for hp in grid[m.split('_')[1]]:
   ss=[]
   for reg in REGS:
    for seed in range(3):
     ds=data(reg,seed,1200);r=run(m,hp,ds,data(reg,seed+1000,400))
     val.append(dict(method=m,hp=hp,regime=reg,seed=seed,**r))
     ss.append(r['mse']/np.var(ds[1][600:]))
   scores[hp]=np.mean(ss)
  chosen[m]=min(scores,key=scores.get); print('validation',m,chosen[m],scores,flush=True)
 for reg in REGS:
  for seed in range(100,112):
   ds=data(reg,seed,2400);ho=data(reg,seed+2000,800)
   for m in MODES:
    r=run(m,chosen[m],ds,ho);test.append(dict(method=m,hp=chosen[m],regime=reg,seed=seed,**r))
  print('complete',reg,flush=True)
 cap=[capacity(reg,c) for reg in REGS for c in (True,False)]
 summary=[]
 for reg in REGS:
  for m in MODES:
   rs=[r for r in test if r['regime']==reg and r['method']==m]
   summary.append(dict(regime=reg,method=m,hp=chosen[m],**{k:np.mean([r[k] for r in rs]) for k in rs[0] if k not in ('regime','method','hp','seed')}))
 for name,rows in [('validation',val),('heldout',test),('summary',summary),('capacity',cap)]:
  with (out/(name+'.csv')).open('w') as f:
   writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
 (out/'config.json').write_text(json.dumps(dict(chosen=chosen,grid=grid,validation_seeds=list(range(3)),test_seeds=list(range(100,112)),test_steps=2400,holdout_steps=800,amax=Amax,numpy=np.__version__),indent=2))
if __name__=='__main__':main()
