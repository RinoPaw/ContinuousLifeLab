import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import numpy as np,json,time,itertools
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
N=12;L=10;CELLS=L*L
def network(seed,edges=24):
 r=np.random.default_rng(seed);i=r.integers(N,size=edges);j=(i+r.integers(1,N,size=edges))%N;k=r.integers(N,size=edges);w=np.exp(r.uniform(-2,1,size=edges))
 src=np.eye(N)[i].T;dst=np.eye(N)[j].T
 return i,j,k,w,src,dst
def diffusion(x,d):
 x=x.reshape(-1,L,L)
 return (x*(1-4*d[:,None,None])+d[:,None,None]*(np.roll(x,1,1)+np.roll(x,-1,1)+np.roll(x,1,2)+np.roll(x,-1,2))).reshape(-1,CELLS)
def step(x,net,d,feed=None,lab=None,dil=.02):
 i,j,k,w,src,dst=net
 f=w[:,None]*x[i]*(.004+x[k])
 f*=np.minimum(1,.4*x/np.maximum(src@f,1e-30))[i]
 if lab is not None:
  # Each tracked atom follows the substrate conversion proportionally.
  # Label is passive and has no effect on rates.
  frac=np.divide(lab,x,out=np.zeros_like(lab),where=x>1e-30)
  lf=f*frac[i];lab=diffusion(lab+(dst-src)@lf,d)
 x=diffusion(x+(dst-src)@f,d)
 if feed is not None:
  x=x*(1-dil)+dil*feed
  if lab is not None:lab*=1-dil
 return x,lab
def feeds():
 a=np.zeros((N,L,L));b=a.copy();c=a.copy()
 a[0,:,:L//2]=1;a[1,:,L//2:]=1
 b[1,:,:L//2]=1;b[0,:,L//2:]=1
 c[2]=1
 return [v.reshape(N,CELLS) for v in (a,b,c)]
A,B,C=feeds()
def prepare(x,which):
 # identical dose and geometry; mix 10% labeled input into each cell.
 feed=A if which==0 else B
 y=x*.9+.1*feed;lab=.1*feed
 return y,lab
def probe(x,net,d,which):
 y,lab=prepare(x,which);mass=lab.sum()
 for _ in range(16):y,lab=step(y,net,d,lab=lab)
 assert abs(lab.sum()-mass)<1e-7 and np.min(lab)>-1e-10 and np.max(lab-y)<1e-8
 p=lab.sum(1)/mass
 # final fraction outside input species; no double counting of cycles
 return [float(1-p[:2].sum()),p.tolist()]
def run(job):
 seed,mode=job;net=network(seed);d=np.full(N,.008 if mode=='local' else .11)
 if mode=='mobile':d[:3]=.11;d[3:]=.008
 rng=np.random.default_rng(seed+50000);x=rng.dirichlet(np.ones(N),CELLS).T
 ends=[];tr=[]
 for feed in (A,B):
  y=x.copy()
  for t in range(400):y,_=step(y,net,d,feed if t<240 else C)
  assert np.min(y)>-1e-10 and abs(y.sum()-CELLS)<1e-7
  ends.append(y)
 results={}
 for h,y in enumerate(ends):
  # random whole-cell permutation maintains local chemical composition and total abundance.
  perm=np.random.default_rng(seed+60000).permutation(CELLS)
  for name,z in [('native',y),('shuffle',y[:,perm]),('mixed',np.repeat(y.mean(1,keepdims=True),CELLS,axis=1))]:
   results[f'{h}_{name}']=[probe(z,net,d,w) for w in (0,1)]
 def score(name):
  a,b=results[f'0_{name}'],results[f'1_{name}']
  return min(a[0][0]-b[0][0],b[1][0]-a[1][0])
 return dict(seed=seed,mode=mode,history_distance=float(np.abs(ends[0]-ends[1]).sum()/CELLS),score={n:score(n) for n in ('native','shuffle','mixed')},probes=results)
if __name__=='__main__':
 t=time.monotonic();jobs=list(itertools.product(range(96),('local','mobile','fast')))
 with ProcessPoolExecutor(max_workers=16) as ex:rows=list(ex.map(run,jobs,chunksize=3))
 Path('results.json').write_text(json.dumps(rows,separators=(',',':')))
 print('runs',len(rows),'seconds',time.monotonic()-t,flush=True)
 for m in ('local','mobile','fast'):
  z=[r for r in rows if r['mode']==m]
  print(m,[(n,sum(r['score'][n]>.005 for r in z),float(np.mean([r['score'][n] for r in z]))) for n in ('native','shuffle','mixed')],flush=True)
 print('top',[(r['seed'],r['mode'],r['score']) for r in sorted(rows,key=lambda x:x['score']['native'],reverse=True)[:12]],flush=True)
