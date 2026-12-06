"""D27 offline hypothesis families and matched-budget intervention discrimination."""
import sys,csv,json,time,itertools
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from diagnostics.d25 import benchmark as d25
SEEDS=list(range(500,512));REGS=['modulated_decay','gated_hold']
FAMILIES=['static','constant','parallel','lpv','hybrid']
POLICIES=['random','fixed','separation','posterior']
H=24;BLOCKS=40
def rngs(seed):
 return [np.random.default_rng(x) for x in np.random.SeedSequence(seed).spawn(2)]
def inputs(seed,n,kind):
 r,_=rngs(seed);u=np.clip(.65*r.normal(size=n),-1,1)
 if kind=='block':u=np.repeat(np.where(r.normal(size=(n+23)//24)>=0,np.sqrt(.4),-np.sqrt(.4)),24)[:n]
 return u
def dataset(reg,seed,n,kind):
 u=inputs(seed,n,kind);_,r=rngs(seed);noise=r.normal(0,.03,n)
 f=l=s=0.;V=[];S=[];A=[]
 for x in u:
  f=.65*f+.35*x;l=.93*l+.07*x;s,a,b=d25.plant(reg,np.array(f),np.array(l),np.array(x),np.array(s))
  V.append([f,l,x]);S.append(float(s));A.append(float(a))
 return np.array(V),np.array(S)+noise,np.array(S),np.array(A)
def features(v):
 f,l,u=v.T
 return np.column_stack([np.ones(len(v)),f,l,u,f*f,l*l,u*u,f*l,f*u,l*u])
def gate_grid(v):
 sd=np.maximum(v.std(axis=0),.05)
 # Generic axis-aligned and mixed directions, standardized on observed training inputs.
 dirs=np.array([[1,0,0],[0,1,0],[0,0,1],[1,1,0],[1,-1,0]])
 specs=[]
 for direction,threshold,slope,(lo,hi) in itertools.product(dirs,[-1.,0.,1.],[1.,3.,6.],[(.05,.95),(.2,.8),(.2,.95),(.95,.05)]):
  w=direction/sd/np.linalg.norm(direction)*slope;bias=-threshold*slope
  specs.append([*w,bias,lo,hi])
 return np.array(specs)
def filter_design(a,x):
 # a [c,t], x [c,t,d] or [1,t,d]; output linear state response to coefficients.
 c,n=a.shape;d=x.shape[-1];out=np.empty((c,n,d));state=np.zeros((c,d))
 for t in range(n):
  state=a[:,t,None]*state+x[:,t,:];out[:,t,:]=state
 return out
def design(family,spec,v):
 x=features(v);n=len(v);c=len(spec)
 if family=='static':return x[None,:,:],None
 if family=='constant':return filter_design(np.broadcast_to(spec[:,0,None],(c,n)),x[None,:,:]),np.broadcast_to(spec[:,0,None],(c,n))
 if family=='parallel':
  a=np.broadcast_to(spec[:,0,None],(c,n));b=np.broadcast_to(spec[:,1,None],(c,n))
  return np.concatenate([filter_design(a,x[None,:,:]),filter_design(b,x[None,:,:])],axis=2),None
 g=d25.sig(spec[:,:3]@v.T+spec[:,3,None]);a=spec[:,4,None]+(spec[:,5]-spec[:,4])[:,None]*g
 if family=='hybrid':
  z=x[None,:,:4];x=np.concatenate([(1-g[:,:,None])*z,g[:,:,None]*z],axis=2)
 else:x=x[None,:,:]
 return filter_design(a,x),a
def specs(family,v):
 poles=[.15,.35,.55,.75,.9,.97]
 if family=='static':return np.zeros((1,1))
 if family=='constant':return np.array(poles)[:,None]
 if family=='parallel':return np.array(list(itertools.combinations(poles,2)))
 return gate_grid(v)
def fit(family,train,val):
 v,y,_,_=train;vv,yy,_,_=val;ss=specs(family,v);best=None
 for start in range(0,len(ss),24):
  sp=ss[start:start+24];x,_=design(family,sp,v);z,_=design(family,sp,vv)
  xt=x.transpose(0,2,1);gram=xt@x;rhs=xt@y
  d=x.shape[-1];w=np.linalg.solve(gram+np.eye(d)*1e-5,rhs[...,None])[...,0]
  tr=np.mean((np.einsum('ctd,cd->ct',x,w)-y)**2,axis=1)
  va=np.mean((np.einsum('ctd,cd->ct',z,w)-yy)**2,axis=1)
  i=np.argmin(va)
  if best is None or va[i]<best['val_mse']:
   best=dict(family=family,spec=sp[i],w=w[i],train_mse=float(tr[i]),val_mse=float(va[i]),candidates=len(ss))
 return best
def predict(m,v):
 x,a=design(m['family'],m['spec'][None,:],v)
 return x[0]@m['w'],None if a is None else a[0]
def advance(m,s,v):
 f,l,u=v.T;x=features(v);sp=m['spec'];w=m['w'];fam=m['family']
 if fam=='static':return np.column_stack([x@w,np.zeros(len(v))])
 if fam=='constant':return np.column_stack([sp[0]*s[:,0]+x@w,np.zeros(len(v))])
 if fam=='parallel':return np.column_stack([sp[0]*s[:,0]+x@w[:10],sp[1]*s[:,1]+x@w[10:]])
 g=d25.sig(v@sp[:3]+sp[3]);a=sp[4]+(sp[5]-sp[4])*g
 b=(1-g)*(x[:,:4]@w[:4])+g*(x[:,:4]@w[4:]) if fam=='hybrid' else x@w
 return np.column_stack([a*s[:,0]+b,np.zeros(len(v))])
def library(r):
 a=np.sqrt(.4);x=np.ones(H)*a;half=x.copy();half[H//2:]*=-1
 pulse=np.zeros(H);pulse[::2]=np.sqrt(.8);iid=r.choice([-a,a],size=H)
 return np.stack([x,-x,half,-half,pulse,-pulse,iid,-iid])
def forecast(models,states,f,l,lib):
 k=len(lib);fs=np.full(k,f);ls=np.full(k,l)
 ss=[np.broadcast_to(s,(k,2)).copy() for s in states];out=[]
 for t in range(H):
  u=lib[:,t];fs=.65*fs+.35*u;ls=.93*ls+.07*u;v=np.column_stack([fs,ls,u])
  ss=[advance(m,s,v) for m,s in zip(models,ss)]
  out.append(np.stack([s.sum(axis=1) for s in ss],axis=1))
 return np.stack(out,axis=1),ss,fs,ls
def softmax(x):
 z=np.exp(x-np.max(x));return z/z.sum()
def selftest():
 v,_,_,_=dataset(REGS[0],2,50,'white');r=np.random.default_rng(3)
 for fam in FAMILIES:
  sp=specs(fam,v)[0];x,a=design(fam,sp[None,:],v)
  m=dict(family=fam,spec=sp,w=r.normal(0,.1,x.shape[-1]))
  y,_=predict(m,v);s=np.zeros((1,2));out=[]
  for vv in v:s=advance(m,s,vv[None,:]);out.append(s.sum())
  np.testing.assert_allclose(y,out,atol=1e-10)
 np.testing.assert_allclose(np.sum(library(r)**2,axis=1),H*.4)
 print('D27 free-run design and matched-energy selftests passed',flush=True)
def probe(reg,seed,models,policy,white_best,block_best,gate_best):
 r,noise_rng=rngs(seed+4000);choice_rng=np.random.default_rng(seed+5000)
 noise=noise_rng.normal(0,.03,(BLOCKS,H));f=l=z=0.;states=[np.zeros(2) for m in models]
 logw=np.zeros(len(models));sigma2=max(1e-8,min(m['val_mse'] for m in models))
 counts=np.zeros(8);err=np.zeros(len(models));gaps=[];records=[]
 for t in range(BLOCKS):
  lib=library(r);pred,ss,fs,ls=forecast(models,states,f,l,lib)
  weights=softmax(logw);p=np.ones(len(models))/len(models) if policy=='separation' else .95*weights+.05/len(models)
  mu=pred@p
  score=np.sum(np.sum((pred-mu[:,:,None])**2*p,axis=2),axis=1)/sigma2
  if policy=='random':idx=choice_rng.integers(8)
  elif policy=='fixed':idx=2*(t%3)+choice_rng.integers(2)
  else:idx=int(np.argmax(score))
  counts[idx]+=1;gaps.append(score[idx]);yy=[]
  for u in lib[idx]:
   f=.65*f+.35*u;l=.93*l+.07*u
   z,a,b=d25.plant(reg,np.array(f),np.array(l),np.array(u),np.array(z));yy.append(float(z))
  y=np.array(yy)+noise[t];e=np.sum((pred[idx]-y[:,None])**2,axis=0)
  err+=e;logw-=e/(2*sigma2);logw-=logw.max()
  states=[s[idx] for s in ss];assert np.allclose([f,l],[fs[idx],ls[idx]])
  if t+1 in (1,5,10,20,40):
   w=softmax(logw);sel=int(np.argmax(w))
   records.append(dict(regime=reg,seed=seed,policy=policy,blocks=t+1,selected=FAMILIES[sel],white_best=FAMILIES[white_best],block_best=FAMILIES[block_best],gate_best=FAMILIES[gate_best],white_hit=int(sel==white_best),block_hit=int(sel==block_best),gate_hit=int(sel==gate_best),posterior_max=w.max(),posterior_entropy=-np.sum(w*np.log(np.maximum(w,1e-300))),mean_score=np.mean(gaps),selected_realized_mse=err[sel]/((t+1)*H),**{'weight_'+m:w[i] for i,m in enumerate(FAMILIES)},**{'probe%d'%i:counts[i]/(t+1) for i in range(8)}))
 return records
def run_seed(reg,seed):
 train=dataset(reg,seed,1600,'white');val=dataset(reg,seed+1000,800,'white')
 white=dataset(reg,seed+2000,800,'white');block=dataset(reg,seed+3000,800,'block')
 models=[fit(f,train,val) for f in FAMILIES]
 rows=[];preds=[];gates=[];mse=[];bmse=[];gateerr=[]
 for m in models:
  yp,a=predict(m,white[0]);bp,ba=predict(m,block[0])
  preds.append(yp);gates.append(a)
  me=np.mean((yp-white[2])**2);be=np.mean((bp-block[2])**2)
  ge=-1 if a is None else np.sqrt(np.mean((a-white[3])**2))
  bg=-1 if ba is None else np.sqrt(np.mean((ba-block[3])**2))
  mse.append(me);bmse.append(be);gateerr.append(ge if ge>=0 else np.inf)
  rows.append(dict(regime=reg,seed=seed,family=m['family'],candidates=m['candidates'],train_mse=m['train_mse'],val_mse=m['val_mse'],white_mse=me,block_mse=be,white_gate_rmse=ge,block_gate_rmse=bg,spec=json.dumps(m['spec'].tolist()),weights=json.dumps(m['w'].tolist())))
 sigma2=min(m['val_mse'] for m in models)
 r=np.random.default_rng(seed+6000)
 lib=library(r);p,_,_,_=forecast(models,[np.zeros(2) for m in models],0.,0.,lib)
 pairs=[]
 for i,j in itertools.combinations(range(len(models)),2):
  delta=np.mean((preds[i]-preds[j])**2)
  g=-1 if gates[i] is None or gates[j] is None else np.sqrt(np.mean((gates[i]-gates[j])**2))
  score=np.sum((p[:,:,i]-p[:,:,j])**2,axis=1)/(2*sigma2)
  pairs.append(dict(regime=reg,seed=seed,first=FAMILIES[i],second=FAMILIES[j],val_ratio=max(models[i]['val_mse'],models[j]['val_mse'])/sigma2,white_gap_over_noise=delta/sigma2,gate_gap=g,mean_probe_kl=score.mean(),max_probe_kl=score.max(),max_probe=int(np.argmax(score))))
 probes=[]
 for pol in POLICIES:probes+=probe(reg,seed,models,pol,int(np.argmin(mse)),int(np.argmin(bmse)),int(np.argmin(gateerr)))
 return rows,pairs,probes
def save(out,name,rows):
 with (out/(name+'.csv')).open('w') as f:
  wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
def main():
 reg=sys.argv[1];out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False);selftest()
 rows=[];pairs=[];probes=[];start=time.monotonic()
 for seed in SEEDS:
  rr,pp,pr=run_seed(reg,seed);rows+=rr;pairs+=pp;probes+=pr
  save(out,'fits',rows);save(out,'pairs',pairs);save(out,'probes',probes)
  print(reg,seed,[(x['family'],round(x['white_gate_rmse'],4),round(x['white_mse'],6)) for x in rr],flush=True)
 (out/'config.json').write_text(json.dumps(dict(regime=reg,seeds=SEEDS,train=1600,validation=800,test=800,probe_horizon=H,probe_blocks=BLOCKS,families=FAMILIES,policies=POLICIES,elapsed_seconds=time.monotonic()-start,numpy=np.__version__),indent=2))
 print('DONE',reg,len(rows),len(pairs),len(probes),flush=True)
if __name__=='__main__':main()
