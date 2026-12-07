"""Post-hoc reconstruction from logged observations."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from continuous_life.effort import *
for lag in (0,40,100,180):
 for arm in ('credit_low','credit_adaptive'):
  vals=[]
  for s in range(4500,4508):
   with np.load(f'runs/stage3d-l{lag}/{lag}_{s}_{arm}.npz',allow_pickle=False) as z:
    d=dict(zip(COLS,z['trace'].T));log=z['effort'];n=len(log)
    _,_,eps,_=env.exogenous(s,N)
    est=Delay();ix=np.arange(20*n).reshape(n,20)
    ends=d['next_E'][19:20*n:20]+eps[20:20*n+1:20,1]
    obs=d['obs_E'][ix];y=ends-obs[:,0]+20*env.BASAL+d['motor'][ix].sum(1)
    c=np.maximum(0,d['obs_c'][ix]).mean(1)
    valid=((obs>.03)&(obs<1.97)).all(1)&(ends>.03)&(ends<1.97)
    pred=np.array([est.observe(c0,y0,ok) for c0,y0,ok in zip(c,y,valid)])
    vals.append([np.mean(pred*20==lag),int(pred[-1]*20==lag),np.mean(abs(log[:,1])==.65)])
  print(lag,arm,'mean accuracy',np.mean(np.array(vals)[:,0]),'final correct',sum(v[1] for v in vals),'full chosen',np.mean(np.array(vals)[:,2]))
