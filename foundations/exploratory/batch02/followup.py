import numpy as np,json,statistics
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from batch import chemistry,N
def score(p,q):
 return min((p[0]-q[0])/max(q[0],.02),(q[1]-p[1])/max(p[1],.02))
def job(args):
 seed,e,d=args;i,j,k,w=chemistry(seed,e)
 def rate(x,kk=k):
  f=w*x[i]*(.004+x[kk]);tot=np.bincount(i,weights=f,minlength=N)
  f*=np.minimum(1.,.4*x/np.maximum(tot,1e-30))[i]
  return np.bincount(i,weights=f,minlength=N),np.bincount(j,weights=f,minlength=N)
 def evolve(x,t,feed):
  x=x.copy()
  for _ in range(t):
   out,inc=rate(x);x=(1-d)*(x+inc-out);x[feed]+=d
  return x
 def normalize(x):
  x=x.copy();x[:3]=.1;x[3:]*=.7/max(x[3:].sum(),1e-30)
  assert abs(x.sum()-1)<1e-8
  return x
 def probe(x,kk=k):
  x=normalize(x);res=np.zeros(2);first=rate(x,kk)[0][:2].copy()
  for _ in range(8):
   out,inc=rate(x,kk);res+=out[:2];x=x+inc-out
  return res.tolist(),first.tolist()
 result=[]
 for init in range(3):
  base=np.random.default_rng(10000+init).dirichlet(np.ones(N)*5)
  a,b=[evolve(base,400,f) for f in (0,1)]
  ab=evolve(a,400,1);ba=evolve(b,400,0)
  for delay in (100,400):
   xa,xb,xab,xba=[evolve(x,delay,2) for x in (a,b,ab,ba)]
   p,q,r,s=[probe(x) for x in (xa,xb,xab,xba)]
   p0,q0=[probe(x,(k+1)%N) for x in (xa,xb)]
   result.append(dict(init=init,delay=delay,specialization=score(p[0],q[0]),first_step=score(p[1],q[1]),switch=score(s[0],r[0]),switch_first_step=score(s[1],r[1]),swapped=score(p0[0],q0[0]),p=p[0],q=q[0],after_b=r[0],after_a=s[0]))
 return dict(seed=seed,edges=e,dil=d,results=result)
if __name__=='__main__':
 rows=json.loads(Path('results.json').read_text())
 candidates=[(r['seed'],r['edges'],r['dil']) for r in rows if r['delay']==100 and score(r['p0'],r['p1'])>.1]
 with ProcessPoolExecutor(max_workers=12) as ex:out=list(ex.map(job,candidates))
 Path('followup.json').write_text(json.dumps(out,separators=(',',':')))
 for delay in (100,400):
  def allpass(a,field):return all(r[field]>.1 for r in a['results'] if r['delay']==delay)
  good=[a for a in out if allpass(a,'specialization')]
  both=[a for a in good if allpass(a,'switch')]
  first=[a for a in both if allpass(a,'first_step') and allpass(a,'switch_first_step')]
  print('delay',delay,'candidates',len(out),'robust',len(good),'reversible',len(both),'first_step',len(first))
  for a in sorted(both,key=lambda a:min(r['switch'] for r in a['results'] if r['delay']==delay),reverse=True)[:4]:
   print(a['seed'],a['edges'],a['dil'],[r for r in a['results'] if r['delay']==delay][0])
