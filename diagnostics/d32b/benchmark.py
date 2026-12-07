"""Bounded online constructive graph growth."""
import sys,json,time,itertools
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from diagnostics.d27 import benchmark as d27
from diagnostics.d30 import benchmark as d30
from diagnostics.d31.output_baseline import filt
SEEDS=list(range(1200,1212));REGS=['mult','gated','composed','switch']
POLICIES=['small','rich','grow','grow_prune','blind']
N=6144;B=128;WINDOW=768;CAP=16;PEN=2e-5;K=8;X=('x',)
POLES=(.4,.7,.9,.97)
def environment(reg,seed,n,kind='white',phase=None):
 r,nr=d27.rngs(seed);u=np.clip(.65*r.normal(size=n),-1,1)
 if kind=='block':u=np.repeat(r.choice([-.65,.65],size=(n+23)//24),24)[:n]
 f=l=s=h=j=0.;truth=[]
 phases=['modulated_decay','gated_hold','mult_memory','modulated_decay']
 for t,x in enumerate(u):
  f=.65*f+.35*x;l=.93*l+.07*x
  if reg=='composed':
   h=.81*h+.19*x;j=.91*j+.09*np.tanh(3*h)*x;s=.3*h+.8*j
  else:
   rr={'mult':'mult_memory','gated':'gated_hold'}.get(reg,phases[min(3,t//(n//4)) if phase is None else phase])
   s,_=d30.plant(rr,f,l,x,s)
  truth.append(s)
 z=np.array(truth);return u,z+nr.normal(0,.03,n),z
def deps(node):
 return () if node==X else node[2:] if node[0]=='lp' else node[1:]
def depth(n):return 0 if n==X else 1+max(map(depth,deps(n)))
def feature(node,u,cache):
 if node in cache:return cache[node]
 if node==X:z=u
 elif node[0]=='lp':
  a=node[1];x=feature(node[2],u,cache);z=filt(np.full(len(u),a),((1-a)*x)[:,None])[:,0]
 elif node[0]=='prod':z=feature(node[1],u,cache)*feature(node[2],u,cache)
 elif node[0]=='tanh':z=np.tanh(3*feature(node[1],u,cache))
 elif node[0]=='delay':z=np.r_[0.,feature(node[1],u,cache)[:-1]]
 else:raise ValueError(node)
 cache[node]=z;return z
def rich():
 p=[('lp',a,X) for a in POLES];g=[X,*p]
 g += [('prod',x,x) for x in g]
 g += [('prod',*sorted([X,x],key=repr)) for x in p]
 g += [('tanh',p[1]),('tanh',p[2])]
 assert len(g)==CAP
 return tuple(g)
def edit(g,r,allow_prune):
 used={d for n in g for d in deps(n)}
 leaves=[n for n in g if n!=X and n not in used]
 if allow_prune and leaves and (len(g)>=CAP or r.random()<.30):
  n=leaves[r.integers(len(leaves))];return tuple(x for x in g if x!=n),'prune'
 if len(g)>=CAP:return g,'none'
 a=g[r.integers(len(g))];op=r.choice(['lp','prod','tanh','delay'],p=[.35,.35,.2,.1])
 n=('lp',POLES[r.integers(len(POLES))],a) if op=='lp' else ('prod',*sorted([a,g[r.integers(len(g))]],key=repr)) if op=='prod' else (op,a)
 return (g+(n,),'grow') if n not in g and depth(n)<=5 else (g,'none')
def matrix(g,u,cache):return np.column_stack([np.ones(len(u)),*[feature(n,u,cache) for n in g]])
def fit(x,y):
 scale=np.maximum(np.sqrt(np.mean(x*x,axis=0)),.025);v=x/scale
 return np.linalg.solve(v.T@v+np.eye(v.shape[1])*.03,v.T@y)/scale
def trial(reg,seed,policy):
 u,y,z=environment(reg,seed,N);r=np.random.default_rng(seed+5000)
 g=rich() if policy=='rich' else (X,);cache={};rows=[];events=[];totalfits=0;start=time.monotonic()
 for t in range(B,N,B):
  lo=max(0,t-WINDOW);end=t+B
  # Only inputs up through current scored block enter causal feature evaluation.
  # Cache is local to this prefix; no future outcomes enter any fit.
  cache={};prefix=u[:end]
  choices=[(g,'none')]
  if policy in ('grow','grow_prune','blind'):
   for _ in range(K):
    q,op=edit(g,r,policy!='grow')
    if q not in [c[0] for c in choices]:choices.append((q,op))
  evaluated=[]
  for q,op in choices:
   a=matrix(q,prefix,cache);w=fit(a[lo:t],y[lo:t])
   p=a[t:end]@w;mse=np.mean((p-y[t:end])**2);latent=np.mean((p-z[t:end])**2)
   evaluated.append((mse+PEN*len(q),q,op,mse,latent));totalfits+=1
  old=evaluated[0]
  chosen=evaluated[r.integers(1,len(evaluated))] if policy=='blind' and len(evaluated)>1 else min(evaluated,key=lambda e:e[0])
  if policy!='blind' and chosen[0]>=old[0]-1e-5:chosen=old
  g=chosen[1]
  events.append(dict(regime=reg,seed=seed,policy=policy,step=end,operation=chosen[2],nodes=len(g),maxdepth=max(map(depth,g)),preq_mse=old[3],preq_latent=old[4],candidate_mse=chosen[3],candidates=len(evaluated),fits=totalfits,graph=json.dumps(g)))
  if end%(N//4)==0:
   a=matrix(g,prefix,cache);w=fit(a[max(0,end-WINDOW):end],y[max(0,end-WINDOW):end]);totalfits+=1
   phase=end//(N//4)-1
   rr=dict(regime=reg,seed=seed,policy=policy,phase=phase,steps=end,nodes=len(g),maxdepth=max(map(depth,g)),fits=totalfits,elapsed=time.monotonic()-start,graph=json.dumps(g))
   for kind,offset in [('white',2000),('block',3000)]:
    v,_,zz=environment(reg,seed+offset+phase*10000,800,kind,phase);p=matrix(g,v,{})@w
    rr[kind+'_mse']=np.mean((p-zz)**2)
   es=events[-(N//4//B):];rr['preq_mse']=np.mean([e['preq_mse'] for e in es]);rr['preq_latent']=np.mean([e['preq_latent'] for e in es])
   rr['births']=sum(e['operation']=='grow' for e in events);rr['deaths']=sum(e['operation']=='prune' for e in events)
   rows.append(rr)
 return rows,events
def selftest():
 r=np.random.default_rng(1);u=r.normal(size=200)
 for p in POLICIES:
  g=rich() if p=='rich' else (X,)
  for _ in range(200):
   g,_=edit(g,r,True);assert len(g)<=CAP and all(d in g for n in g for d in deps(n))
  a=matrix(g,u,{});aa=matrix(g,u[:100],{});np.testing.assert_allclose(a[:100],aa,atol=1e-10)
 print('graph closure and causal prefix selftests passed',flush=True)
def main():
 reg=sys.argv[1];out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False);selftest()
 rows=[];events=[]
 for seed in SEEDS:
  for p in POLICIES:
   rr,ee=trial(reg,seed,p);rows+=rr;events+=ee
   print(reg,seed,p,[(x['nodes'],round(x['white_mse'],6)) for x in rr],flush=True)
  d27.save(out,'details',rows);d27.save(out,'events',events)
 summary=[]
 for p in POLICIES:
  for ph in range(4):
   rr=[r for r in rows if r['policy']==p and r['phase']==ph]
   summary.append(dict(regime=reg,policy=p,phase=ph,**{k:float(np.mean([r[k] for r in rr])) for k in rr[0] if k not in ('regime','seed','policy','phase','graph')}))
 d27.save(out,'summary',summary)
 (out/'config.json').write_text(json.dumps(dict(regime=reg,seeds=SEEDS,policies=POLICIES,steps=N,block=B,window=WINDOW,cap=CAP,penalty=PEN,proposals=K,numpy=np.__version__),indent=2))
 print('DONE',reg,len(rows),len(events),flush=True)
if __name__=='__main__':main()
