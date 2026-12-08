import numpy as np,json,itertools
from pathlib import Path
from observer import Reaction,observe
N=12;rng=np.random.default_rng(100);i=rng.integers(N,size=24);j=(i+rng.integers(1,N,size=24))%N;k=rng.integers(N,size=24);w=np.exp(rng.uniform(-2,1,size=24))
r=[Reaction((int(a),),(int(b),),(int(c),)) for a,b,c in zip(i,j,k)]
def step(x,off=()):
 cat=x[k].copy();cat[list(off)]=0
 f=w*x[i]*(.004+cat);f*=np.minimum(1,.4*x/np.maximum(np.bincount(i,weights=f,minlength=N),1e-30))[i]
 return x+np.bincount(j,weights=f,minlength=N)-np.bincount(i,weights=f,minlength=N),f,f*cat/(.004+cat)
def evolve(x,t,feed,off=()):
 total=np.zeros(24);cat=total.copy()
 for _ in range(t):
  x,f,c=step(x,off);x*=.99;x[feed]+=.01;total+=f;cat+=c
 return x,total,cat
def probe(x,off=()):
 x=x.copy();x[:3]=.1;x[3:]*=.7/x[3:].sum();s=np.zeros(24)
 for _ in range(8):x,f,c=step(x,off);s+=f
 return [float(s[i==a].sum()) for a in (0,1)]
def score(p,q):return min((p[0]-q[0])/max(q[0],.02),(q[1]-p[1])/max(p[1],.02))
a,b=[evolve(np.full(N,1/N),400,feed)[0] for feed in (0,1)]
aa,bb=[evolve(x,400,2)[0] for x in (a,b)]
rows=[]
for off in [()]+[(v,) for v in range(24)]:
 p,q=[probe(x,off) for x in (aa,bb)]
 c,d=[evolve(x,400,2,off)[0] for x in (a,b)]
 pp,qq=[probe(x) for x in (c,d)]
 rows.append(dict(off=off,probe=score(p,q),wash=score(pp,qq),p=p,q=q,pp=pp,qq=qq))
for key in ('probe','wash'):print(key,sorted(rows,key=lambda x:x[key])[:4])
sensitivity=[]
for f in (.0025,.005,.01,.02,.05):
 obs=[]
 for x in (a,b):
  x,_,_=evolve(x,300,2);x,total,cat=evolve(x,100,2)
  o=observe(r,{2},total,cat,relative=f);obs.append({key:o[key] for key in ('active','raf','cycles','flux_share')})
 sensitivity.append(dict(threshold=f,observations=obs))
print('thresholds',[(z['threshold'],[o['cycles'] for o in z['observations']]) for z in sensitivity])
Path('ablation.json').write_text(json.dumps(dict(ablations=rows,sensitivity=sensitivity),indent=2))
