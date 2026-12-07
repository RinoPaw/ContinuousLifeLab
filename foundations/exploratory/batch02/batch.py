import numpy as np
import json, argparse, time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor

N=12
def chemistry(seed,edges):
 rng=np.random.default_rng(seed)
 i=rng.integers(N,size=edges);j=(i+rng.integers(1,N,size=edges))%N
 k=rng.integers(N,size=edges);w=np.exp(rng.uniform(-2,1,size=edges))
 return i,j,k,w
def batch(args):
 start,count,edges,dil=args
 a=[chemistry(s,edges) for s in range(start,start+count)]
 i,j,k,w=[np.stack(v) for v in zip(*a)]
 off=np.arange(count)[:,None]*N
 ii=(i+off).ravel();jj=(j+off).ravel()
 def rates(x,kk):
  f=w*np.take_along_axis(x,i,1)*(.004+np.take_along_axis(x,kk,1))
  total=np.bincount(ii,weights=f.ravel(),minlength=count*N).reshape(count,N)
  factor=np.minimum(1.,.4*x/np.maximum(total,1e-30))
  f*=np.take_along_axis(factor,i,1)
  out=np.bincount(ii,weights=f.ravel(),minlength=count*N).reshape(count,N)
  inc=np.bincount(jj,weights=f.ravel(),minlength=count*N).reshape(count,N)
  return out,inc
 def evolve(x,steps,feed,kk=k):
  x=x.copy()
  for t in range(steps):
   out,inc=rates(x,kk)
   x=(1-dil)*(x+inc-out)
   x[:,feed(t)]+=dil
  return x
 def match(x):
  y=x.copy();y[:,:3]=.1
  y[:,3:]*=.7/np.maximum(y[:,3:].sum(1,keepdims=True),1e-30)
  return y
 def probe(x,kk=k):
  x=match(x);s=np.zeros((count,2))
  for t in range(8):
   out,inc=rates(x,kk);s+=out[:,:2]
   x=x+inc-out
  return s
 base=np.full((count,N),1/N)
 a0=evolve(base,400,lambda t:0);a1=evolve(base,400,lambda t:1)
 a2=evolve(base,400,lambda t: (t//20)%2)
 ctrl=evolve(base,400,lambda t:2)
 rows=[]
 for delay in (0,30,100):
  x0=evolve(a0,delay,lambda t:2);x1=evolve(a1,delay,lambda t:2)
  xa=evolve(a2,delay,lambda t:2);xc=evolve(ctrl,delay,lambda t:2)
  p0,p1,pa,pc=[probe(x) for x in (x0,x1,xa,xc)]
  # Preserve total mass and reaction graph, relabel catalysts only at probe.
  kswap=(k+1)%N
  q0,q1=probe(x0,kswap),probe(x1,kswap)
  for b in range(count):
   rows.append(dict(seed=start+b,edges=edges,dil=dil,delay=delay,
    p0=p0[b].tolist(),p1=p1[b].tolist(),alt=pa[b].tolist(),control=pc[b].tolist(),
    swapped0=q0[b].tolist(),swapped1=q1[b].tolist(),
    state_gap=float(np.abs(match(x0)[b]-match(x1)[b]).sum())))
 assert np.allclose(a0.sum(1),1) and np.min(a0)>=-1e-12
 return rows

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--workers',type=int,default=8);p.add_argument('--output',required=True);a=p.parse_args()
 jobs=[(s,64,e,d) for s in range(0,256,64) for e in (24,48,96) for d in (.01,.04)]
 t=time.monotonic()
 with ProcessPoolExecutor(max_workers=a.workers) as ex:rows=[r for block in ex.map(batch,jobs) for r in block]
 with Path(a.output).open('x') as f:json.dump(rows,f,separators=(',',':'))
 print(len(rows),'observations',len(jobs)*64,'worlds',round(time.monotonic()-t,2),'seconds')
 for delay in (0,30,100):
  z=[r for r in rows if r['delay']==delay]
  def score(r):
   return min((r['p0'][0]-r['p1'][0])/max(r['p1'][0],.02),(r['p1'][1]-r['p0'][1])/max(r['p0'][1],.02))
  cand=[r for r in z if score(r)>.1]
  alt=[r for r in z if min((r['alt'][i]-r['control'][i])/max(.02,r['control'][i]) for i in (0,1))>.1]
  print('delay',delay,'dual specialization',len(cand),'alternation gain both',len(alt),'top',sorted(cand,key=score,reverse=True)[:2])
