import numpy as np,json,itertools,time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from observer import Reaction,observe
N=12
def run(job):
 seed,edges,dil=job
 rng=np.random.default_rng(seed)
 i=rng.integers(N,size=edges);j=(i+rng.integers(1,N,size=edges))%N
 k=rng.integers(N,size=edges);w=np.exp(rng.uniform(-2,1,size=edges))
 r=[Reaction((int(a),),(int(b),),(int(c),)) for a,b,c in zip(i,j,k)]
 def step(x):
  f=w*x[i]*(.004+x[k]);factor=np.minimum(1,.4*x/np.maximum(np.bincount(i,weights=f,minlength=N),1e-30))
  f*=factor[i];c=f*x[k]/(.004+x[k])
  delta=np.bincount(j,weights=f,minlength=N)-np.bincount(i,weights=f,minlength=N)
  return x+delta,f,c
 def evolve(x,steps,feed):
  old=x.copy();total=np.zeros(edges);cat=total.copy();external=np.zeros(N)
  for _ in range(steps):
   y,f,c=step(x);x=y*(1-dil);x[feed]+=dil;external+=x-y;total+=f;cat+=c
  o=observe(r,{feed},total,cat);balance=np.array([o['balance'].get(v,0) for v in range(N)])
  assert np.allclose(x-old,balance+external,atol=1e-8)
  return x,o
 def history(feed):
  x=np.full(N,1/N);out=[]
  for n in range(8):
   x,o=evolve(x,100,feed if n<4 else 2)
   out.append({key:o[key] for key in ('active','catalytic','raf','cycles','flux_share')})
  return x,out
 def probe(x):
  x=x.copy();x[:3]=.1;x[3:]*=.7/x[3:].sum();flux=np.zeros(edges);cat=flux.copy()
  for _ in range(8):
   x,f,c=step(x);flux+=f;cat+=c
  o=observe(r,{0,1,2},flux,cat)
  return [float(flux[i==v].sum()) for v in (0,1)],o
 a,ha=history(0);b,hb=history(1);p,pa=probe(a);q,pb=probe(b)
 def jac(a,b):
  a=set(a);b=set(b);return len(a&b)/len(a|b) if a|b else 1.
 score=min((p[0]-q[0])/max(q[0],.02),(q[1]-p[1])/max(p[1],.02))
 return dict(seed=seed,edges=edges,dil=dil,score=score,p=p,q=q,history_a=ha,history_b=hb,active_similarity=jac(ha[-1]['active'],hb[-1]['active']),raf_similarity=jac(ha[-1]['raf'],hb[-1]['raf']),cycle_similarity=jac([x for g in ha[-1]['cycles'] for x in g],[x for g in hb[-1]['cycles'] for x in g]),probe_a=pa,probe_b=pb,reactions=[list(map(int,x)) for x in zip(i,j,k)])
if __name__=='__main__':
 jobs=list(itertools.product(range(128),(24,48),(.01,.04)))
 t=time.monotonic()
 with ProcessPoolExecutor(max_workers=12) as ex:rows=list(ex.map(run,jobs,chunksize=4))
 Path('results.json').write_text(json.dumps(rows,separators=(',',':')))
 print(len(rows),'worlds',round(time.monotonic()-t,2),'seconds')
 good=[r for r in rows if r['score']>.1]
 for name,z in [('all',rows),('specialization',good)]:
  print(name,len(z),'active',np.mean([r['active_similarity'] for r in z]),'raf',np.mean([r['raf_similarity'] for r in z]),'cycle',np.mean([r['cycle_similarity'] for r in z]),'distinct RAF',sum(r['raf_similarity']<1 for r in z))
 print('top',[(r['seed'],r['edges'],r['dil'],r['score'],r['active_similarity'],r['raf_similarity'],r['cycle_similarity']) for r in sorted(good,key=lambda r:r['score'],reverse=True)[:8]])
