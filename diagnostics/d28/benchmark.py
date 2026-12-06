"""D28: probe coverage, diminishing predicted separation, and adaptive write refits."""
import sys,csv,json,time,itertools
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from diagnostics.d27 import benchmark as d27
from diagnostics.d25 import benchmark as d25
SEEDS=list(range(600,612));REGS=d27.REGS;FAMS=d27.FAMILIES
H=d27.H;BLOCKS=40
POLICIES=['random','fixed','separation','mix25','coverage','marginal']
PAIRS=np.array(list(itertools.combinations(range(len(FAMS)),2)))
def shape_state(m):
 return 20 if m['family']=='parallel' else len(m['w'])
def filter_block(m,v,s):
 fam=m['family'];sp=m['spec'];x=d27.features(v);out=[]
 if fam=='static':return x,x[-1].copy()
 if fam=='constant':a=np.full(len(v),sp[0]);write=x
 elif fam=='parallel':a=np.broadcast_to(np.repeat(sp,10),(len(v),20));write=np.tile(x,(1,2))
 else:
  g=d25.sig(v@sp[:3]+sp[3]);a=sp[4]+(sp[5]-sp[4])*g
  write=np.concatenate([(1-g[:,None])*x[:,:4],g[:,None]*x[:,:4]],axis=1) if fam=='hybrid' else x
 for i in range(len(v)):
  s=a[i]*s+write[i];out.append(s)
 return np.array(out),s
def scalar_state(m,s):
 if m['family']=='parallel':return np.array([s[:10]@m['w'][:10],s[10:]@m['w'][10:]])
 return np.array([s@m['w'],0.])
def candidate_score(pred,sigma2,counts,accum,policy):
 pair=np.sum((pred[:,:,PAIRS[:,0]]-pred[:,:,PAIRS[:,1]])**2,axis=1)/(2*sigma2)
 score=pair.mean(axis=1)
 if policy=='coverage':score=np.where(counts==counts.min(),score,-np.inf)
 if policy=='marginal':score=np.sum(np.log1p(pair/(1+accum)),axis=1)
 return score,pair
def choose(pred,sigma2,counts,accum,policy,rng,t):
 scores,pair=candidate_score(pred,sigma2,counts,accum,policy)
 if policy=='random' or (policy=='mix25' and rng.random()<.25):idx=rng.integers(8)
 elif policy=='fixed':idx=2*(t%3)+rng.integers(2)
 else:idx=int(np.argmax(scores+rng.uniform(0,1e-12,8)))
 return idx,pair[idx]
def selftest():
 v,_,_,_=d27.dataset(REGS[0],4,50,'white');rng=np.random.default_rng(4)
 for fam in FAMS:
  sp=d27.specs(fam,v)[0];x,_=d27.design(fam,sp[None,:],v)
  m=dict(family=fam,spec=sp,w=rng.normal(0,.1,x.shape[-1]))
  a,s=filter_block(m,v[:23],np.zeros(shape_state(m)))
  b,s=filter_block(m,v[23:],s)
  np.testing.assert_allclose(np.concatenate([a,b]),x[0],atol=1e-10)
  np.testing.assert_allclose(scalar_state(m,s).sum(),d27.predict(m,v)[0][-1],atol=1e-10)
 lib=d27.library(rng);np.testing.assert_allclose(np.sum(lib**2,axis=1),H*.4)
 pred=rng.normal(size=(8,H,5));cnt=np.array([3,2,3,2,3,2,3,2])
 i,_=choose(pred,.001,cnt,np.zeros(len(PAIRS)),'coverage',rng,0);assert cnt[i]==2
 print('D28 filter continuity, matched energy and coverage selftests passed',flush=True)
def evaluate(models,tests,logw,catloss,catcount,counts,online,reg,seed,policy,mode,step):
 rows=[];selected=int(np.argmax(logw));visited=catcount>0
 bal=int(np.argmin(np.mean(catloss[visited]/catcount[visited,None],axis=0)))
 w=d27.softmax(logw);p=counts/counts.sum()
 for kind,(v,truth,gate,designs) in tests.items():
  mse=[];ge=[]
  for m,(x,a) in zip(models,designs):
   mse.append(np.mean((x@m['w']-truth)**2))
   ge.append(-1. if a is None else np.sqrt(np.mean((a-gate)**2)))
  gi=int(np.argmin([x if x>=0 else np.inf for x in ge]));bi=int(np.argmin(mse))
  row=dict(regime=reg,seed=seed,policy=policy,mode=mode,blocks=step,test=kind,
   selected=FAMS[selected],balanced=FAMS[bal],best_output=FAMS[bi],best_gate=FAMS[gi],
   selected_mse=mse[selected],balanced_mse=mse[bal],oracle_mse=mse[bi],
   selected_gate=ge[selected],balanced_gate=ge[bal],oracle_gate=ge[gi],
   output_hit=int(selected==bi),balanced_output_hit=int(bal==bi),
   gate_hit=int(selected==gi),balanced_gate_hit=int(bal==gi),
   posterior_max=w.max(),posterior_entropy=-np.sum(w*np.log(np.maximum(w,1e-300))),
   coverage=int(np.count_nonzero(counts)),action_entropy=-np.sum(p*np.log(np.maximum(p,1e-300)))/np.log(8),
   largest_fraction=p.max(),online_mse=online[selected]/(step*H),input_energy=.4)
  for i,fam in enumerate(FAMS):
   row[fam+'_mse']=mse[i];row[fam+'_gate']=ge[i]
  for i in range(8):row['probe%d'%i]=p[i]
  rows.append(row)
 return rows
def trial(reg,seed,initial,train,tests,policy,mode):
 models=[dict(m,w=m['w'].copy()) for m in initial]
 vtrain,ytrain,_,_=train
 grams=[];rhs=[]
 for m in models:
  x,_=d27.design(m['family'],m['spec'][None,:],vtrain);x=x[0]
  grams.append(x.T@x+np.eye(len(m['w']))*1e-5);rhs.append(x.T@ytrain)
 states=[np.zeros(shape_state(m)) for m in models]
 rng,noise_rng=d27.rngs(seed+4000);choice_rng=np.random.default_rng(seed+5000)
 noise=noise_rng.normal(0,.03,(BLOCKS,H));f=l=z=0.
 logw=np.zeros(len(FAMS));catloss=np.zeros((8,len(FAMS)));catcount=np.zeros(8)
 accum=np.zeros(len(PAIRS));counts=np.zeros(8);online=np.zeros(len(FAMS));rows=[]
 sigma2=max(1e-8,min(m['val_mse'] for m in models))
 for t in range(BLOCKS):
  lib=d27.library(rng)
  if policy in ('random','fixed'):
   if policy=='random':idx=int(choice_rng.integers(8))
   else:idx=int(2*(t%3)+choice_rng.integers(2))
  else:
   pred,_,_,_=d27.forecast(models,[scalar_state(m,s) for m,s in zip(models,states)],f,l,lib)
   idx,pair=choose(pred,sigma2,counts,accum,policy,choice_rng,t);accum+=pair
  counts[idx]+=1;v=[];y=[]
  for u in lib[idx]:
   f=.65*f+.35*u;l=.93*l+.07*u
   z,a,b=d25.plant(reg,np.array(f),np.array(l),np.array(u),np.array(z))
   v.append([f,l,u]);y.append(float(z))
  v=np.array(v);y=np.array(y)+noise[t]
  err=[]
  for i,m in enumerate(models):
   x,states[i]=filter_block(m,v,states[i]);e=y-x@m['w'];err.append(e@e)
   if mode=='refit':
    grams[i]+=x.T@x;rhs[i]+=x.T@y
    m['w']=np.linalg.solve(grams[i],rhs[i])
  err=np.array(err);online+=err;logw-=err/(2*sigma2);logw-=logw.max()
  catloss[idx]+=err;catcount[idx]+=1
  if t+1 in (1,5,10,20,40):
   rows+=evaluate(models,tests,logw,catloss,catcount,counts,online,reg,seed,policy,mode,t+1)
 return rows
def run_seed(reg,seed):
 train=d27.dataset(reg,seed,1600,'white');val=d27.dataset(reg,seed+1000,800,'white')
 models=[d27.fit(f,train,val) for f in FAMS]
 tests={}
 for kind,offset in [('white',2000),('block',3000)]:
  v,y,z,a=d27.dataset(reg,seed+offset,800,kind)
  designs=[]
  for m in models:
   x,g=d27.design(m['family'],m['spec'][None,:],v);designs.append((x[0],None if g is None else g[0]))
  tests[kind]=(v,z,a,designs)
 rows=[]
 for policy in POLICIES:
  for mode in ('frozen','refit'):
   rows+=trial(reg,seed,models,train,tests,policy,mode)
 return rows
def main():
 reg=sys.argv[1];out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False);selftest()
 rows=[];start=time.monotonic()
 for seed in SEEDS:
  rows+=run_seed(reg,seed)
  d27.save(out,'details',rows)
  print(reg,seed,[(r['policy'],r['mode'],r['selected'],round(r['selected_mse'],6),r['coverage']) for r in rows[-120:] if r['blocks']==40 and r['test']=='block'],flush=True)
 keys=['regime','policy','mode','blocks','test'];summary=[]
 for key in sorted(set(tuple(r[k] for k in keys) for r in rows)):
  rr=[r for r in rows if tuple(r[k] for k in keys)==key]
  ignore=keys+['seed','selected','balanced','best_output','best_gate']
  summary.append(dict(zip(keys,key),**{k:np.mean([r[k] for r in rr]) for k in rr[0] if k not in ignore}))
 d27.save(out,'summary',summary)
 (out/'config.json').write_text(json.dumps(dict(regime=reg,seeds=SEEDS,policies=POLICIES,modes=['frozen','refit'],blocks=BLOCKS,horizon=H,elapsed_seconds=time.monotonic()-start,numpy=np.__version__),indent=2))
 print('DONE',reg,len(rows),flush=True)
if __name__=='__main__':main()
