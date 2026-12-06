"""D29: joint passive/intervention evidence, gate reselection and structure selection."""
import sys,csv,json,time,itertools
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from diagnostics.d27 import benchmark as d27
from diagnostics.d25 import benchmark as d25
SEEDS=list(range(700,712));REGS=d27.REGS;FAMS=d27.FAMILIES
ALPHAS=[.1,.325,.5,.9]
H=24;BLOCKS=40;CUT=32*H
def intervention(reg,seed):
 r,n=d27.rngs(seed+4000);choice=np.random.default_rng(seed+5000)
 f=l=s=0.;V=[];Y=[];S=[];A=[];ids=[]
 for t in range(BLOCKS):
  lib=d27.library(r);idx=2*(t%3)+choice.integers(2)
  for u in lib[idx]:
   f=.65*f+.35*u;l=.93*l+.07*u
   s,a,b=d25.plant(reg,np.array(f),np.array(l),np.array(u),np.array(s))
   V.append([f,l,u]);S.append(float(s));A.append(float(a));ids.append(idx)
 return np.array(V),np.array(S)+n.normal(0,.03,len(S)),np.array(S),np.array(A),np.array(ids)
def mixed_test(reg,seed,n=800):
 r,nr=d27.rngs(seed);f=l=s=0.;V=[];S=[];A=[]
 for t in range(0,n,H):
  lib=d27.library(r);u=lib[r.integers(8)]
  for q in u[:min(H,n-t)]:
   f=.65*f+.35*q;l=.93*l+.07*q
   s,a,b=d25.plant(reg,np.array(f),np.array(l),np.array(q),np.array(s))
   V.append([f,l,q]);S.append(float(s));A.append(float(a))
 return np.array(V),np.array(S)+nr.normal(0,.03,n),np.array(S),np.array(A)
def stats(x,y):
 return x.transpose(0,2,1)@x, (x.transpose(0,2,1)@y[...,None])[...,0]
def mse(x,w,y):
 return np.mean((np.einsum('ctd,cd->ct',x,w)-y)**2,axis=1)
def solve(gp,rp,ga,ra,alpha,npas,nact):
 # Equivalent total sample mass, independent of alpha. No test data.
 n=npas+nact;g=n*((1-alpha)*gp/npas+alpha*ga/nact)
 rhs=n*((1-alpha)*rp/npas+alpha*ra/nact)
 return np.linalg.solve(g+np.eye(g.shape[-1])*1e-5,rhs[...,None])[...,0]
def fit_grid(family,train,val,active,ss):
 v,y,_,_=train;vv,yy,_,_=val;av,ay,_,_,_=active
 best={a:None for a in ALPHAS}
 for start in range(0,len(ss),24):
  sp=ss[start:start+24];x,_=d27.design(family,sp,v);z,_=d27.design(family,sp,vv)
  ax,_=d27.design(family,sp,av)
  gp,rp=stats(x,y);ga,ra=stats(ax[:,:CUT],ay[:CUT])
  for a in ALPHAS:
   w=solve(gp,rp,ga,ra,a,len(y),CUT)
   vw=mse(z,w,yy);va=mse(ax[:,CUT:],w,ay[CUT:])
   score=(1-a)*vw+a*va;i=int(np.argmin(score))
   if best[a] is None or score[i]<best[a]['score']:
    best[a]=dict(family=family,spec=sp[i],w=w[i],score=float(score[i]),val_white=float(vw[i]),val_active=float(va[i]))
 return best
def evaluate(m,tests):
 d={}
 for kind,(v,y,z,a) in tests.items():
  p,g=d27.predict(m,v)
  d[kind+'_mse']=float(np.mean((p-z)**2))
  d[kind+'_gate']=float(np.sqrt(np.mean((g-a)**2))) if g is not None else -1.
 return d
def selftest():
 r=np.random.default_rng(4);x=r.normal(size=(1,20,4));z=r.normal(size=(1,12,4))
 y=r.normal(size=20);q=r.normal(size=12);gp,rp=stats(x,y);ga,ra=stats(z,q)
 w=solve(gp,rp,ga,ra,12/32,20,12)[0]
 xx=np.concatenate([x[0],z[0]]);yy=np.r_[y,q]
 np.testing.assert_allclose(w,np.linalg.solve(xx.T@xx+np.eye(4)*1e-5,xx.T@yy))
 for reg in REGS:
  v,y,s,a,ids=intervention(reg,3)
  assert len(v)==BLOCKS*H
  np.testing.assert_allclose(np.sum(v[:,2].reshape(-1,H)**2,axis=1),H*.4)
 print('D29 weighted statistics and energy selftest passed',flush=True)
def run_seed(reg,seed):
 train=d27.dataset(reg,seed,1600,'white');val=d27.dataset(reg,seed+1000,800,'white')
 active=intervention(reg,seed)
 tests=dict(white=d27.dataset(reg,seed+2000,800,'white'),block=d27.dataset(reg,seed+3000,800,'block'),mixed=mixed_test(reg,seed+6000))
 rows=[];selected=[]
 initial=[d27.fit(f,train,val) for f in FAMS]
 models={}
 for f,m in zip(FAMS,initial):
  pv,_=d27.predict(m,val[0]);pa,_=d27.predict(m,active[0])
  vw=float(np.mean((pv-val[1])**2));va=float(np.mean((pa[CUT:]-active[1][CUT:])**2))
  for a in ALPHAS:
   models['frozen',a,f]=dict(m,score=(1-a)*vw+a*va,val_white=vw,val_active=va)
  fixed=fit_grid(f,train,val,active,m['spec'][None,:])
  grid=fit_grid(f,train,val,active,d27.specs(f,train[0]))
  for a in ALPHAS:
   models['write',a,f]=fixed[a];models['reselect',a,f]=grid[a]
 for (mode,a,f),m in models.items():
  rows.append(dict(regime=reg,seed=seed,mode=mode,alpha=a,family=f,
    val_white=m['val_white'],val_active=m['val_active'],val_score=m['score'],
    gate_changed=int(not np.array_equal(m['spec'],initial[FAMS.index(f)]['spec'])),
    spec=json.dumps(m['spec'].tolist()),weights=json.dumps(m['w'].tolist()),**evaluate(m,tests)))
 for mode in ('frozen','write','reselect'):
  for a in ALPHAS:
   rr=[r for r in rows if r['mode']==mode and r['alpha']==a]
   best=min(rr,key=lambda r:r['val_score'])
   passive_family=min(initial,key=lambda m:m['val_mse'])['family']
   retained=next(r for r in rr if r['family']==passive_family)
   scalar=[r for r in rr if r['white_gate']>=0]
   for policy,r in [('dynamic',best),('retain',retained)]:
    selected.append(dict(regime=reg,seed=seed,mode=mode,alpha=a,policy=policy,selected=r['family'],passive_family=passive_family,
     val_score=r['val_score'],gate_changed=r['gate_changed'],
     **{k:r[k] for k in ('white_mse','block_mse','mixed_mse','white_gate','block_gate','mixed_gate')},
     **{k+'_oracle':min(x[k] for x in (scalar if k.endswith('gate') else rr)) for k in ('white_mse','block_mse','mixed_mse','white_gate','block_gate','mixed_gate')}))
 return rows,selected
def main():
 reg=sys.argv[1];out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False);selftest();start=time.monotonic()
 rows=[];sel=[]
 for seed in SEEDS:
  r,s=run_seed(reg,seed);rows+=r;sel+=s
  d27.save(out,'families',rows);d27.save(out,'selected',sel)
  print(reg,seed,[(x['mode'],x['selected'],round(x['white_mse'],6),round(x['block_mse'],6),round(x['white_gate'],4)) for x in s if x['alpha']==.5 and x['policy']=='dynamic'],flush=True)
 keys=['mode','alpha','policy'];summary=[]
 for key in sorted(set(tuple(r[k] for k in keys) for r in sel)):
  rr=[r for r in sel if tuple(r[k] for k in keys)==key]
  vals={}
  for k in rr[0]:
   if k in keys+['regime','seed','selected','passive_family']:continue
   z=[r[k] for r in rr if not k.endswith('_gate') or r[k]>=0]
   vals[k]=float(np.mean(z)) if z else -1.
  summary.append(dict(regime=reg,**dict(zip(keys,key)),**vals,scalar_count=sum(r['white_gate']>=0 for r in rr),family_switches=sum(r['selected']!=r['passive_family'] for r in rr)))
 d27.save(out,'summary',summary)
 (out/'config.json').write_text(json.dumps(dict(regime=reg,seeds=SEEDS,alphas=ALPHAS,passive_train=1600,passive_validation=800,active_train=CUT,active_validation=BLOCKS*H-CUT,tests=800,elapsed_seconds=time.monotonic()-start,numpy=np.__version__),indent=2))
 print('DONE',reg,len(rows),len(sel),flush=True)
if __name__=='__main__':main()
