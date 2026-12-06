"""D30: input-matched history contrasts under noisy observations."""
import sys,csv,json,time,math
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from diagnostics.d27 import benchmark as d27
REGS=['mult_memory','modulated_decay','gated_hold']
SEEDS=list(range(800,812));L=32;G=64;R=12;NOISE=.03
W=np.stack([.35*.65**np.arange(L-1,-1,-1),.07*.93**np.arange(L-1,-1,-1)])
RIGHT=W.T@np.linalg.inv(W@W.T);NULL=np.eye(L)-RIGHT@W
DECAY=np.array([.65**L,.93**L])
def sig(x):return 1/(1+np.exp(-np.clip(x,-40,40)))
def plant(reg,f,l,u,s):
 if reg==REGS[0]:a=.88;b=.45*l*u
 elif reg==REGS[1]:a=.25+.68/(1+math.exp(-5*l));b=.25*f
 else:
  g=1/(1+math.exp(-16*(f-.15)));a=.12+.84*g;b=(1-g)*.65*l
 return a*s+b,a
def history(target,direction,sign,f,l):
 center=RIGHT@(target-DECAY*np.array([f,l]))
 if np.max(np.abs(center))>.99:raise ValueError('infeasible target')
 # Same projected direction on repeats, scale to respect action box.
 limit=np.min((.98-np.abs(center))/(np.abs(direction)+1e-12))
 u=center+sign*min(limit,.8)*direction
 assert np.max(np.abs(u))<=1 and np.max(np.abs(W@u+DECAY*[f,l]-target))<1e-10
 return u
def generate(reg,seed,mode):
 rng,nr=d27.rngs(seed);f=l=s=0.;groups=[];allrows=[];obs=nr.normal(0,NOISE)
 for j in range(G):
  base=.45*rng.uniform(-1,1,L)+rng.uniform(-.32,.32)
  target=W@base;direction=NULL@rng.normal(size=L);direction/=np.max(np.abs(direction))
  probe=rng.uniform(-1,1);records=[]
  for rep in range(R):
   pair={}
   for sign in rng.permutation([-1,1]):
    if mode=='reset':f=l=s=0.;obs=nr.normal(0,NOISE)
    for u in history(target,direction,sign,f,l):
     old=s;f=.65*f+.35*u;l=.93*l+.07*u;s,a=plant(reg,f,l,u,s)
     newobs=s+nr.normal(0,NOISE);allrows.append((f,l,u,old,s,False,obs,newobs));obs=newobs
    old=s;y0=obs
    f=.65*f+.35*probe;l=.93*l+.07*probe;s,a=plant(reg,f,l,probe,s)
    y1=s+nr.normal(0,NOISE);allrows.append((f,l,probe,old,s,True,obs,y1));obs=y1
    pair[sign]=(old,s,y0,y1,f,l,a)
   pos=np.array(pair[1]);neg=np.array(pair[-1]);d=pos-neg
   assert max(abs(d[4]),abs(d[5]),abs(d[6]))<1e-10
   assert abs(d[1]-pos[6]*d[0])<1e-10
   records.append([*d[:4],pos[6]])
  groups.append((np.array([pos[4],pos[5],probe]),np.array(records)))
 # Baseline and contrast use the same single noisy observation per tick.
 arr=np.array(allrows);y=arr[:,7];yp=arr[:,6]
 return np.array([g[0] for g in groups]),np.array([g[1] for g in groups]),arr,y,yp
def test_inputs(seed):
 return np.concatenate([d27.dataset('modulated_decay',seed+2000,800,k)[0] for k in ('white','block')])
def true_gate(reg,v):
 f,l,u=v.T
 if reg==REGS[0]:return np.full(len(v),.88)
 if reg==REGS[1]:return .25+.68*sig(5*l)
 return .12+.84*sig(16*(f-.15))
def selftest():
 np.testing.assert_allclose(W@NULL,np.zeros_like(W),atol=1e-12)
 for reg in REGS:
  for mode in ('reset','continuous'):
   v,r,arr,y,yp=generate(reg,1,mode)
   np.testing.assert_allclose(r[:,:,1],r[:,:,0]*r[:,:,4],atol=1e-10)
   assert len(arr)==G*R*2*(L+1)
 print('history projection, causal contrast and budget selftests passed',flush=True)
def candidates(v):
 sd=np.maximum(v.std(axis=0),.05)
 dirs=np.array([[1,0,0],[0,1,0],[0,0,1],[1,1,0],[1,-1,0]])
 out=[np.zeros(4)]
 for d in dirs:
  for slope in (1.,3.,6.):
   for t in (-1.,0.,1.):
    out.append(np.r_[d/np.linalg.norm(d)*slope,-t*slope])
 return np.array(out),sd
def bounded(A,B,C,d,e):
 # Minimize quadratic in two bounded endpoint coefficients.
 # Hessian may be indefinite for IV; enumerate box faces and interior.
 limit=.995
 trial=[[0,0],[0,limit],[limit,0],[limit,limit]]
 for q in (0.,limit):
  if C>1e-15:trial.append([q,np.clip((e-B*q)/C,0,limit)])
  if A>1e-15:trial.append([np.clip((d-B*q)/A,0,limit),q])
 det=A*C-B*B
 if A>0 and C>0 and det>1e-15:
  x=(C*d-B*e)/det;y=(A*e-B*d)/det
  if 0<=x<=limit and 0<=y<=limit:trial.append([x,y])
 t=np.array(trial);x,y=t.T
 loss=A*x*x+2*B*x*y+C*y*y-2*d*x-2*e*y
 i=np.argmin(loss);return loss[i],t[i]
def moments(r,method):
 if method=='oracle':
  x,y=r[:,:,0],r[:,:,1]
  return np.mean(x*x,axis=1),np.mean(x*y,axis=1)
 x,y=r[:,:,2],r[:,:,3]
 if method=='ols':return np.mean(x*x,axis=1),np.mean(x*y,axis=1)
 if method=='mean_ols':return x.mean(axis=1)**2,x.mean(axis=1)*y.mean(axis=1)
 # All distinct-replicate cross products; avoids same-sample denominator noise.
 n=x.shape[1];den=n*(n-1)
 return (x.sum(1)**2-np.sum(x*x,axis=1))/den,(x.sum(1)*y.sum(1)-np.sum(x*y,axis=1))/den
def gate_fit(v,r,method):
 grid,sd=candidates(v);x=v/sd;A,B=moments(r,method)
 def obj(th):
  g=sig(x@th[:3]+th[3]);h=1-g
  return bounded(np.sum(A*h*h),np.sum(A*h*g),np.sum(A*g*g),np.sum(B*h),np.sum(B*g))
 vals=[obj(t) for t in grid];order=np.argsort([z[0] for z in vals]);best=None
 for idx in order[:3]:
  th=grid[idx].copy();score,ends=vals[idx]
  for step in (2.,1.,.5,.25,.125,.0625):
   for _ in range(4):
    improved=False
    for k in range(4):
     for sign in (-1,1):
      q=th.copy();q[k]=np.clip(q[k]+sign*step,-20,20)
      sc,en=obj(q)
      if sc<score-1e-13:th,score,ends=q,sc,en;improved=True
    if not improved:break
  if best is None or score<best[0]:best=(score,np.r_[th[:3]/sd,th[3],ends])
 return best[1]
def eval_gate(spec,v):
 return spec[4]+(spec[5]-spec[4])*sig(v@spec[:3]+spec[3])
def output_poly(arr,y,yp,test):
 v=arr[:,:3];x=d27.features(v);X=np.column_stack([yp[:,None]*x,x])
 w=np.linalg.solve(X.T@X+np.eye(X.shape[1])*1e-5,X.T@y)
 return np.clip(d27.features(test)@w[:x.shape[1]],0,.995),w
def output_logistic(v,y,yp,test):
 grid,sd=candidates(v);x=v/sd;phi=d27.features(v);lin=phi[:,:4]
 def obj(th):
  g=sig(x@th[:3]+th[3]);h=1-g
  Z=np.column_stack([phi,g[:,None]*lin])
  X=np.column_stack([h*yp,g*yp,y])
  K=np.linalg.solve(Z.T@Z+np.eye(Z.shape[1])*1e-5,Z.T@X)
  gram=X.T@X-X.T@Z@K
  return bounded(gram[0,0],gram[0,1],gram[1,1],gram[0,2],gram[1,2])
 vals=[obj(t) for t in grid];order=np.argsort([z[0] for z in vals]);best=None
 for idx in order[:2]:
  th=grid[idx].copy();score,ends=vals[idx]
  for step in (2.,1.,.5,.25,.125):
   for _ in range(3):
    improved=False
    for k in range(4):
     for sign in (-1,1):
      q=th.copy();q[k]=np.clip(q[k]+sign*step,-20,20);sc,en=obj(q)
      if sc<score-1e-13:th,score,ends=q,sc,en;improved=True
    if not improved:break
  if best is None or score<best[0]:best=(score,np.r_[th[:3]/sd,th[3],ends])
 return eval_gate(best[1],test),best[1]
def run_seed(reg,seed,mode):
 v,r,arr,y,yp=generate(reg,seed,mode);test=test_inputs(seed);a=true_gate(reg,test)
 true_x=r[:,:,0];A,B=moments(r,'iv');signal=np.mean(true_x**2)
 ratio=signal/(2*NOISE**2)
 rows=[];groups=[]
 for j in range(G):
  groups.append(dict(regime=reg,seed=seed,mode=mode,group=j,f=v[j,0],l=v[j,1],u=v[j,2],true_gate=r[j,0,4],true_dx_mean=true_x[j].mean(),true_dx_rms=np.sqrt(np.mean(true_x[j]**2)),obs_dx_mean=r[j,:,2].mean(),obs_dy_mean=r[j,:,3].mean(),iv_a=A[j],iv_b=B[j],oracle_identity_max=np.max(np.abs(r[j,:,1]-true_x[j]*r[j,:,4]))))
 estimators=[]
 for method in ('oracle','ols','mean_ols','iv'):
  sp=gate_fit(v,r,method);estimators.append((method,eval_gate(sp,test),sp))
 p,w=output_poly(arr,y,yp,test);estimators.append(('output_poly_all',p,w))
 mask=arr[:,5]>0
 p,w=output_logistic(arr[mask,:3],y[mask],yp[mask],test)
 estimators.append(('output_logistic_probe',p,w))
 for method,p,sp in estimators:
  e=(p-a)**2
  rows.append(dict(regime=reg,seed=seed,mode=mode,method=method,steps=len(arr),white_rmse=np.sqrt(e[:800].mean()),block_rmse=np.sqrt(e[800:].mean()),gate_rmse=np.sqrt(e.mean()),pred_gate_mean=p.mean(),pred_gate_sd=p.std(),true_gate_sd=a.std(),dx_rms=np.sqrt(signal),contrast_snr=ratio,repeat_mean_snr=np.mean(true_x.mean(axis=1)**2)/(2*NOISE**2/R),iv_positive_fraction=np.mean(A>0),iv_sum=A.sum(),iv_signal_ratio=A.sum()/max(np.sum(np.mean(true_x**2,axis=1)),1e-30),strong_fraction=np.mean(np.abs(true_x.mean(axis=1))>=.1),oracle_identity_max=np.max(np.abs(r[:,:,1]-true_x*r[:,:,4])),input_energy=np.mean(arr[:,2]**2),spec=json.dumps(sp.tolist())))
 return rows,groups
def main():
 reg=sys.argv[1];out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False);start=time.monotonic()
 rows=[];groups=[]
 for seed in SEEDS:
  for mode in ('reset','continuous'):
   rr,gg=run_seed(reg,seed,mode);rows+=rr;groups+=gg
   print(reg,seed,mode,'dx',round(rr[0]['dx_rms'],5),'snr',round(rr[0]['repeat_mean_snr'],4),[(r['method'],round(r['white_rmse'],5)) for r in rr],flush=True)
  d27.save(out,'details',rows);d27.save(out,'groups',groups)
 summary=[]
 for mode in ('reset','continuous'):
  for method in ('oracle','ols','mean_ols','iv','output_poly_all','output_logistic_probe'):
   rr=[r for r in rows if r['mode']==mode and r['method']==method]
   summary.append(dict(regime=reg,mode=mode,method=method,**{k:float(np.mean([r[k] for r in rr])) for k in rr[0] if k not in ('regime','seed','mode','method','spec')}))
 d27.save(out,'summary',summary)
 (out/'config.json').write_text(json.dumps(dict(regime=reg,seeds=SEEDS,history_length=L,groups=G,repeats=R,noise_sd=NOISE,steps_per_trajectory=G*R*2*(L+1),elapsed_seconds=time.monotonic()-start,numpy=np.__version__),indent=2))
 print('DONE',reg,len(rows),len(groups),flush=True)
if __name__=='__main__':main()
