import numpy as np,json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
N=12
def run(job):
 seed,rep,mode=job
 rng=np.random.default_rng(seed);E=36
 i=rng.integers(N,size=E);j=(i+rng.integers(1,N,size=E))%N;k=rng.integers(N,size=E);w=np.exp(rng.uniform(-2,1,E))
 def step(x,c):
  f=w*x[i]*(.004+x[c]);tot=np.bincount(i,weights=f,minlength=N)
  f*=np.minimum(1.,.4*x/np.maximum(tot,1e-30))[i]
  return x+np.bincount(j,weights=f,minlength=N)-np.bincount(i,weights=f,minlength=N),f
 def evolve(x,c,feed,T,r):
  x=x.copy();c=c.copy()
  for t in range(T):
   x,f=step(x,c);x*=.98;x[feed]+=.02
   if r.random()<.5:
    q=r.integers(E);h=c[q]
    if mode=='local':
     cand=np.flatnonzero(i==h)
     if len(cand):
      p=f[cand];c[q]=j[r.choice(cand,p=(p+1e-8)/(p.sum()+len(p)*1e-8))]
    else:c[q]=r.integers(N)
  return x,c
 def probe(c):
  x=np.full(N,1/N);s=np.zeros(2)
  for _ in range(12):
   x,f=step(x,c);s+=np.bincount(i,weights=f,minlength=N)[:2]
  return s.tolist()
 r=np.random.default_rng(rep+50000);x=r.dirichlet(np.ones(N)*5);c=k.copy();a=[]
 for cycle in range(10):
  x,c=evolve(x,c,cycle%2,300,r);x,c=evolve(x,c,2,100,r)
  a.append(probe(c))
 def score(p,q):return min((p[0]-q[0])/max(.02,q[0]),(q[1]-p[1])/max(.02,p[1]))
 scores=[score(a[t],a[t+1]) for t in range(0,len(a),2)]
 return dict(seed=seed,rep=rep,mode=mode,probe=a,scores=scores)
if __name__=='__main__':
 jobs=[(s,r,m) for s in (18,67) for r in range(16) for m in ('local','random')]
 with ProcessPoolExecutor(max_workers=12) as ex:rows=list(ex.map(run,jobs))
 Path('cycles.json').write_text(json.dumps(rows,separators=(',',':')))
 for s in (18,67):
  for m in ('local','random'):
   z=[r for r in rows if r['seed']==s and r['mode']==m];v=[x for r in z for x in r['scores']]
   print(s,m,'positive',sum(x>0 for x in v),'over10%',sum(x>.1 for x in v),'pairs',len(v),'median',np.median(v),'all5',sum(min(r['scores'])>.1 for r in z))
