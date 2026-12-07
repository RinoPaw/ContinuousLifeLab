"""Secondary bounded-grid free-running fit on full matched trajectories."""
import sys,itertools,json,time
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from diagnostics.d31 import benchmark as q
from diagnostics.d30 import benchmark as b
from diagnostics.d27 import benchmark as d27
def filt(a,x):
 n,d=x.shape;C=32;pad=(-n)%C
 a=np.pad(a,(0,pad),constant_values=1).reshape(-1,C)
 x=np.pad(x,((0,pad),(0,0))).reshape(-1,C,d)
 p=np.cumprod(a,axis=1);z=p[:,:,None]*np.cumsum(x/p[:,:,None],axis=1)
 s=np.zeros(d)
 for j in range(len(p)):
  z[j]+=p[j,:,None]*s;s=z[j,-1]
 return z.reshape(-1,d)[:n]
def fit(trace):
 v,y=trace[:,:3],trace[:,3];phi=d27.features(v);cut=int(.8*len(v));sd=np.maximum(v[:cut].std(0),.05)
 specs=[np.r_[np.zeros(4),p,p] for p in (.2,.5,.8,.9)]
 for axis,slope,threshold,ends in itertools.product(range(3),(2.,6.),(0.,.5),((.1,.9),(.9,.1))):
  w=np.zeros(3);w[axis]=slope/sd[axis];specs.append(np.r_[w,-slope*threshold,ends])
 best=None
 for sp in specs:
  g=b.sig(v@sp[:3]+sp[3]);a=sp[4]+(sp[5]-sp[4])*g
  z=filt(a,np.column_stack([phi,g[:,None]*phi[:,:4]]))
  w=np.linalg.solve(z[:cut].T@z[:cut]+np.eye(z.shape[1])*1e-5,z[:cut].T@y[:cut])
  loss=np.mean((z[cut:]@w-y[cut:])**2)
  if best is None or loss<best[0]:best=(loss,sp,w)
 return best
def selftest():
 r=np.random.default_rng(9);a=r.uniform(.1,.9,99);x=r.normal(size=(99,4));s=np.zeros(4);z=[]
 for aa,xx in zip(a,x):s=aa*s+xx;z.append(s)
 np.testing.assert_allclose(filt(a,x),z,atol=1e-10)
def main():
 reg=sys.argv[1];out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False);selftest();rows=[]
 for seed in q.SEEDS[:3]:
  for pol in ('uniform','allocate'):
   _,trace,energy=q.generate(reg,seed,pol);loss,sp,w=fit(trace)
   v=b.test_inputs(seed);a=b.true_gate('gated_hold' if reg=='strong_gated' else reg,v);e=(b.eval_gate(sp,v)-a)**2
   rows.append(dict(regime=reg,seed=seed,policy=pol,val_mse=loss,white_rmse=np.sqrt(e[:800].mean()),block_rmse=np.sqrt(e[800:].mean()),spec=json.dumps(sp.tolist()),weights=json.dumps(w.tolist()),steps=len(trace),energy=energy))
   print(reg,seed,pol,rows[-1]['white_rmse'],flush=True);d27.save(out,'details',rows)
 print('DONE',reg,flush=True)
if __name__=='__main__':main()
