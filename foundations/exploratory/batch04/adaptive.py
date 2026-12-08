import numpy as np,json,time,argparse
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
N=12
def run(job):
 seed,mode,mu=job
 rng=np.random.default_rng(seed)
 E=36;i=rng.integers(N,size=E);j=(i+rng.integers(1,N,size=E))%N;k=rng.integers(N,size=E);w=np.exp(rng.uniform(-2,1,E))
 base=np.full(N,1/N)
 def rate(x,c):
  f=w*x[i]*(.004+x[c]);tot=np.bincount(i,weights=f,minlength=N)
  f*=np.minimum(1.,.4*x/np.maximum(tot,1e-30))[i]
  return f
 def step(x,c):
  f=rate(x,c)
  return x+np.bincount(j,weights=f,minlength=N)-np.bincount(i,weights=f,minlength=N),f
 def evolve(x,c,feed,T,rs):
  x=x.copy();c=c.copy();r=np.random.default_rng(rs)
  for t in range(T):
   x,f=step(x,c);x*=.98;x[feed]+=.02
   if mode!='fixed' and r.random()<mu:
    q=r.integers(E);h=c[q]
    if mode=='local':
     cand=np.flatnonzero(i==h)
     if len(cand):
      p=f[cand];z=r.choice(cand,p=(p+1e-8)/(p.sum()+len(p)*1e-8))
      c[q]=j[z]
    else:c[q]=r.integers(N)
  assert np.min(x)>-1e-10 and abs(x.sum()-1)<1e-8
  return x,c
 def probe(c):
  x=base.copy();s=np.zeros(2)
  for _ in range(12):
   x,f=step(x,c);s+=np.bincount(i,weights=f,minlength=N)[:2]
  return s
 a,ca=evolve(base,k,0,300,seed+100);b,cb=evolve(base,k,1,300,seed+100)
 aa,caa=evolve(a,ca,2,100,seed+200);bb,cbb=evolve(b,cb,2,100,seed+200)
 ab,cab=evolve(a,ca,1,300,seed+300);ba,cba=evolve(b,cb,0,300,seed+300)
 pa,pb,pab,pba=map(probe,(caa,cbb,cab,cba))
 def score(p,q):return float(min((p[0]-q[0])/max(.02,q[0]),(q[1]-p[1])/max(.02,p[1])))
 return dict(seed=seed,mode=mode,mu=mu,gap=float(np.mean(caa!=cbb)),score=score(pa,pb),switch=score(pba,pab),pa=pa.tolist(),pb=pb.tolist(),pab=pab.tolist(),pba=pba.tolist(),ca=caa.tolist(),cb=cbb.tolist())
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',required=True);p.add_argument('--offset',type=int,default=0);a=p.parse_args()
 jobs=[(s,m,u) for s in range(a.offset,a.offset+48) for m in ('local','random','fixed') for u in (.1,.5)]
 t=time.monotonic()
 with ProcessPoolExecutor(max_workers=12) as ex: rows=list(ex.map(run,jobs))
 Path(a.output).write_text(json.dumps(rows,separators=(',',':')))
 print('runs',len(rows),'seconds',round(time.monotonic()-t,2))
 for m in ('local','random','fixed'):
  for u in (.1,.5):
   z=[r for r in rows if r['mode']==m and r['mu']==u]
   print(m,u,'gap',np.mean([r['gap'] for r in z]),'dual',sum(r['score']>.1 for r in z),'switch',sum(r['score']>.1 and r['switch']>.1 for r in z))
 print('top',sorted([r for r in rows if r['mode']=='local'],key=lambda r:min(r['score'],r['switch']),reverse=True)[:2])
