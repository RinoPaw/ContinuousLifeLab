import sys,json,time,math
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from diagnostics.d30 import benchmark as b
from diagnostics.d27 import benchmark as d27
REGS=[*b.REGS,'strong_gated'];SEEDS=list(range(1000,1012))
POLICIES=['uniform','select','allocate'];G=48;K=4;PRE=3;R=12;E=3.2;L=b.L;VAR=2*b.NOISE**2;Z=1.959963984540054
def plant(reg,f,l,u,s):
 if reg=='strong_gated':
  z,a=b.plant('gated_hold',f,l,u,s/5);return 5*z,a
 return b.plant(reg,f,l,u,s)
def make_context(r):
 while True:
  target=b.W@(.45*r.uniform(-1,1,L)+r.uniform(-.32,.32))
  bound=np.abs(b.RIGHT@target)+np.abs(b.RIGHT)@b.DECAY
  if bound.max()<.32 and bound@bound<E:break
 pool=[]
 for kind in range(K):
  pair=[]
  for side in range(2):
   for it in range(10000):
    if kind==0:x=r.normal(size=L)
    elif kind==1:x=np.repeat(r.normal(size=L//4),4)
    elif kind==2:x=np.sin(np.arange(L)*r.uniform(.25,1.5)+r.uniform(0,6.28))
    else:x=r.normal(size=L)*np.linspace(.2,1,L)**(1 if side else -1)
    z=b.NULL@x;z/=max(np.linalg.norm(z),1e-30)
    if np.max(bound+np.sqrt(E)*np.abs(z))<=.999:break
   else:raise RuntimeError('direction infeasible')
   pair.append(z)
  pool.append(pair)
 return target,np.array(pool),r.choice([-1.,1.])*.6
def history(target,dir,f,l):
 c=b.RIGHT@(target-b.DECAY*[f,l]);u=c+np.sqrt(E-c@c)*dir
 assert np.max(np.abs(u))<=1 and abs(u@u-E)<1e-10
 assert np.max(np.abs(b.W@u+b.DECAY*[f,l]-target))<1e-10
 return u
def allocations(strength,policy):
 n=np.full(G,R,dtype=int)
 if policy!='allocate':return n
 n[:]=4;k=np.maximum(strength**2-VAR/PRE,0)/VAR
 for _ in range(G*(R-4)):
  score=np.log1p(k/(1+n*k));score[n>=24]=-np.inf
  n[np.argmax(score)]+=1
 assert n.sum()==G*R and n.min()>=4 and n.max()<=24
 return n
def generate(reg,seed,policy):
 rng,nr=d27.rngs(seed);order=np.random.default_rng(seed+1000);select=np.random.default_rng(seed+2000)
 contexts=[make_context(rng) for _ in range(G)]
 f=l=s=0.;trace=[];energy=0.;steps=0;choices=[];strength=[];rows=[]
 def pair(j,k):
  nonlocal f,l,s,energy,steps
  target,pool,probe=contexts[j];vals={}
  for side in order.permutation([0,1]):
   u=history(target,pool[k,side],f,l)
   for q in np.r_[u,probe]:
    old=s;f=.65*f+.35*q;l=.93*l+.07*q;s,a=plant(reg,f,l,q,s)
    y=s+nr.normal(0,b.NOISE);trace.append([f,l,q,y]);energy+=q*q;steps+=1
   vals[side]=np.array([old,s,trace[-2][3],trace[-1][3],f,l,a])
  pos,neg=vals[0],vals[1];d=pos-neg
  assert max(abs(d[4:]))<1e-10 and abs(d[1]-pos[6]*d[0])<1e-10
  return np.r_[d[:4],pos[6]],np.r_[pos[4:6],probe]
 for j in range(G):
  pre=np.array([[pair(j,k)[0] for _ in range(PRE)] for k in range(K)])
  scores=np.abs(pre[:,:,2].mean(1));rand=select.integers(K)
  k=int(rand if policy=='uniform' else np.argmax(scores))
  choices.append(k);strength.append(scores[k])
 n=allocations(np.array(strength),policy)
 for j in range(G):
  rr=[]
  for _ in range(n[j]):
   x,v=pair(j,choices[j]);rr.append(x)
  rows.append((v,np.array(rr),choices[j],strength[j]))
 expected=2*(K*PRE+R)*sum(E+c[2]**2 for c in contexts)
 assert abs(energy-expected)<1e-7 and steps==G*(K*PRE+R)*2*(L+1)
 return rows,np.array(trace),energy
def confidence(x,y,n):
 c=Z*Z*VAR/n;A=x*x-c;B=-2*x*y;C=y*y-c
 cuts=[0.,.995];disc=B*B-4*A*C
 if abs(A)>1e-16 and disc>=0:
  cuts.extend(q for q in ((-B-np.sqrt(disc))/(2*A),(-B+np.sqrt(disc))/(2*A)) if 0<q<.995)
 elif abs(A)<=1e-16 and abs(B)>1e-16:
  q=-C/B
  if 0<q<.995:cuts.append(q)
 cuts=sorted(set(cuts));ints=[]
 for lo,hi in zip(cuts[:-1],cuts[1:]):
  mid=(lo+hi)/2
  if A*mid*mid+B*mid+C<=0:
   if ints and abs(ints[-1][1]-lo)<1e-12:ints[-1]=(ints[-1][0],hi)
   else:ints.append((lo,hi))
 width=ints[-1][1]-ints[0][0] if ints else .995
 return ints,width
def profile_fit(v,x,y,n):
 grid,sd=b.candidates(v);xx=v/sd
 def obj(t):
  a=np.clip(t[4]+(t[5]-t[4])*b.sig(xx@t[:3]+t[3]),0,.995)
  return np.sum(n*(y-a*x)**2/(1+a*a))
 trials=[]
 for g in grid:
  for lo,hi in ((.1,.9),(.3,.8),(.9,.1),(.5,.5)):
   t=np.r_[g,lo,hi];trials.append((obj(t),t))
 best=None
 for _,t in sorted(trials,key=lambda z:z[0])[:3]:
  t=t.copy();loss=obj(t)
  for step in (1.,.5,.25,.1,.05,.025):
   for _ in range(3):
    for k in range(6):
     for sign in (-1,1):
      q=t.copy();q[k]+=sign*step*(.25 if k>=4 else 1)
      q[:4]=np.clip(q[:4],-20,20);q[4:]=np.clip(q[4:],0,.995)
      sc=obj(q)
      if sc<loss:loss,t=sc,q
  if best is None or loss<best[0]:best=(loss,t)
 t=best[1];return np.r_[t[:3]/sd,t[3:]]
def local_metrics(rows,reg,seed,policy):
 groups=[];vs=[];xs=[];ys=[];ns=[]
 for j,(v,r,k,strength) in enumerate(rows):
  x,y=r[:,2:4].mean(0);n=len(r);a=r[0,4];ints,width=confidence(x,y,n)
  accept=len(ints)==1 and width<=.25
  cover=(y-a*x)**2<=Z*Z*VAR*(1+a*a)/n
  est=(ints[0][0]+ints[-1][1])/2 if ints else .4975
  groups.append(dict(regime=reg,seed=seed,policy=policy,group=j,n=n,choice=k,pilot_strength=strength,dx_true=r[:,0].mean(),dx_obs=x,dy_obs=y,true_gate=a,estimate=est,width=width,accepted=int(accept),covered=int(cover),empty=int(not ints),disjoint=int(len(ints)>1),intervals=json.dumps(ints),f=v[0],l=v[1],u=v[2]))
  vs.append(v);xs.append(x);ys.append(y);ns.append(n)
 spec=profile_fit(np.array(vs),np.array(xs),np.array(ys),np.array(ns))
 return groups,spec
def run_seed(reg,seed,policy):
 rows,trace,energy=generate(reg,seed,policy);groups,spec=local_metrics(rows,reg,seed,policy)
 test=b.test_inputs(seed);truth=b.true_gate('gated_hold' if reg=='strong_gated' else reg,test)
 pred=b.eval_gate(spec,test);e=(pred-truth)**2
 acc=[x for x in groups if x['accepted']]
 return dict(regime=reg,seed=seed,policy=policy,steps=len(trace),energy=energy,
  dx_rms=np.sqrt(np.mean([x['dx_true']**2 for x in groups])),coverage=np.mean([x['covered'] for x in groups]),
  accepted_fraction=len(acc)/G,accepted_count=len(acc),accepted_covered=sum(x['covered'] for x in acc),
  accepted_sqerr=sum((x['estimate']-x['true_gate'])**2 for x in acc),width=np.mean([x['width'] for x in groups]),
  empty_fraction=np.mean([x['empty'] for x in groups]),disjoint_fraction=np.mean([x['disjoint'] for x in groups]),
  white_rmse=np.sqrt(e[:800].mean()),block_rmse=np.sqrt(e[800:].mean()),spec=json.dumps(spec.tolist())),groups
def main():
 reg=sys.argv[1];out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False);start=time.monotonic()
 rows=[];groups=[]
 for seed in SEEDS:
  for p in POLICIES:
   r,g=run_seed(reg,seed,p);rows.append(r);groups+=g
   print(reg,seed,p,round(r['dx_rms'],5),r['accepted_count'],round(r['white_rmse'],5),flush=True)
  d27.save(out,'details',rows);d27.save(out,'groups',groups)
 summary=[]
 for p in POLICIES:
  rr=[r for r in rows if r['policy']==p];ac=sum(r['accepted_count'] for r in rr)
  summary.append(dict(regime=reg,policy=p,**{k:float(np.mean([r[k] for r in rr])) for k in rr[0] if k not in ('regime','seed','policy','spec','accepted_covered','accepted_sqerr')},
   accepted_total=ac,conditional_coverage=sum(r['accepted_covered'] for r in rr)/ac if ac else -1,conditional_rmse=np.sqrt(sum(r['accepted_sqerr'] for r in rr)/ac) if ac else -1))
 d27.save(out,'summary',summary)
 (out/'config.json').write_text(json.dumps(dict(regime=reg,seeds=SEEDS,policies=POLICIES,contexts=G,candidates=K,pilot_repeats=PRE,avg_confirmation_repeats=R,history_energy=E,probe_magnitude=.6,noise_sd=b.NOISE,elapsed_seconds=time.monotonic()-start,numpy=np.__version__),indent=2))
 print('DONE',reg,len(rows),len(groups),flush=True)
if __name__=='__main__':main()
