"""Fixed-followup utilization observer on existing C2 trajectories."""
import sys,json
from pathlib import Path
import numpy as np
root=Path(sys.argv[1]); N=1024;on=512*N;end=1024*N;w=128*N
old=root/'c2-multiverse-20261210-v1';dose=root/'c2-dose-20261210-v1'
def read(d,f,n):return np.fromfile(d/f,dtype='<u8').reshape(-1,n).astype(np.int64)
def F(r):
 a=4*((r>>3)&3)+((r>>6)&3);b=4*((r>>9)&3)+((r>>12)&3)
 return 256*(r&3)+16*np.minimum(a,b)+np.maximum(a,b)
def scan(d):
 h=read(d,'lineage.bin',8);e=read(d,'events.bin',8);f=read(d,'flux.bin',10);c=read(d,'contexts.bin',9)
 b=h[h[:,1]!=2];birth=h[h[:,1]==1];n=int(b[:,2].max())+1
 assert np.array_equal(b[:,2],np.arange(1,n))
 bt=np.full(n,end,dtype=np.int64);bt[b[:,2]]=b[:,0];fc=np.zeros(n,dtype=np.int64);fc[b[:,2]]=F(b[:,7])
 assert np.array_equal(f[:,6],birth[:,2]) and np.array_equal(f[:,0],birth[:,0])
 assert np.array_equal(f[:,9],birth[:,3])
 ac=e[e[:,1]==0];assert np.all(ac[:,0]>=bt[ac[:,5]])
 assert np.all(f[:,1]>=bt[f[:,2]]) and np.all(f[:,0]>=f[:,1])
 ct=c[c[:,5]==1]; child=ct[:,3];pos=np.searchsorted(birth[:,2],child)
 assert np.all(pos<len(birth))
 assert np.array_equal(birth[pos][:,[0,2,4,5]],ct[:,[0,3,1,2]])
 # Count event incidence and unique carrier engagement, same age horizon.
 def counts(ids,t):
  assert np.all(ids>0) and np.all(t>=bt[ids])
  m=t<bt[ids]+w
  return np.bincount(ids[m],minlength=n)
 activation=counts(ac[:,5],ac[:,0]);assembly=counts(birth[:,4],birth[:,0]);material=counts(f[:,2],f[:,0])
 offered=counts(c[:,1],c[:,0])+counts(c[:,2],c[:,0])
 used=counts(ct[:,1],ct[:,0])+counts(ct[:,2],ct[:,0])
 # Each successful context child counts once per parent role. Distinct parent IDs verified.
 assert np.all(ct[:,1]!=ct[:,2])
 continuing=used[child]>0
 second=counts(ct[continuing,1],ct[continuing,0])+counts(ct[continuing,2],ct[continuing,0])
 born_used=np.zeros(n,dtype=bool);born_used[child]=True
 prior=np.unique(fc[b[b[:,0]<on,2]])
 cohort=birth[(birth[:,0]>=on)&(birth[:,0]<768*N)]
 ids=cohort[:,2];novel=~np.isin(fc[ids],prior);changed=fc[ids]!=fc[cohort[:,4]]
 # Cohort and its direct child can both receive full 128 sweep followup.
 assert np.all(bt[ids]+2*w<=end)
 def stat(q):
  z=ids[q]
  res=dict(n=len(z),born_used=int(born_used[z].sum()))
  for name,arr in [('activation',activation),('assembly',assembly),('material',material),('offered',offered),('used',used),('second',second)]:
   res[name+'_carriers']=int((arr[z]>0).sum());res[name+'_events']=int(arr[z].sum())
  return res
 post=c[c[:,0]>=on]
 return dict(rate=float(post[:,5].mean()),cohorts={k:stat(m) for k,m in [('all',np.ones(len(ids),bool)),('novel',novel),('existing',~novel),('changed',changed),('unchanged',~changed),('born_used',born_used[ids]),('born_copy',~born_used[ids])]})
rows=[]
for seed in range(260900,260908):
 for arm in ['I','B','U0','U-','U+']:
  d=old/str(seed)/'runs'/('U' if arm=='U0' else arm) if arm in ['I','B','U0'] else dose/str(seed)/('minus' if arm=='U-' else 'plus')
  rows.append(dict(seed=seed,arm=arm,**scan(d)))
out=Path(sys.argv[2]);out.mkdir(exist_ok=False);(out/'results.json').write_text(json.dumps(rows,indent=2)+'\n')
print(json.dumps(rows,separators=(',',':')))
