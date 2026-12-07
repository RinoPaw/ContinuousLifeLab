import numpy as np,json
from pathlib import Path
from batch import chemistry,N
i,j,k,w=chemistry(100,24);d=.01
def rate(x,kk=k):
 f=w*x[i]*(.004+x[kk]);tot=np.bincount(i,weights=f,minlength=N)
 f*=np.minimum(1.,.4*x/np.maximum(tot,1e-30))[i]
 return np.bincount(i,weights=f,minlength=N),np.bincount(j,weights=f,minlength=N)
def ev(x,t,feed):
 x=x.copy()
 for _ in range(t):
  out,inc=rate(x);x=(1-d)*(x+inc-out);x[feed]+=d
 return x
def probe(x,kk=k):
 x=x.copy();x[:3]=.1;x[3:]*=.7/x[3:].sum()
 initial=rate(x,kk)[0][:2].tolist();s=np.zeros(2)
 for _ in range(8):
  a,b=rate(x,kk);s+=a[:2];x=x+b-a
 return initial,s.tolist()
rows=[]
for init in range(8):
 x=np.random.default_rng(50000+init).dirichlet(np.ones(N)*5)
 for cycle in range(10):
  feed=cycle%2;x=ev(x,400,feed);x=ev(x,400,2)
  p,q=probe(x);swap,_=probe(x,(k+1)%N)
  rows.append(dict(init=init,cycle=cycle,feed=feed,first=p,total=q,swap=swap))
Path('cycles.json').write_text(json.dumps(rows,indent=2))
for key in ('first','total','swap'):
 def check(a,b):
  return a[key][0]>b[key][0] and b[key][1]>a[key][1]
 pairs=[(rows[t],rows[t+1]) for t in range(0,len(rows),2)]
 print(key,sum(check(a,b) for a,b in pairs),'/',len(pairs))
for feed in (0,1):
 z=[r for r in rows if r['feed']==feed]
 print('feed',feed,'first',np.mean([r['first'] for r in z],axis=0),'total',np.mean([r['total'] for r in z],axis=0))
