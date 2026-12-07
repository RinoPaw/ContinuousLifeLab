import sys,json,itertools,time
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from diagnostics.d31 import benchmark as q
from diagnostics.d31.output_baseline import filt
from diagnostics.d30 import benchmark as b
from diagnostics.d27 import benchmark as d27
SEEDS=list(range(1100,1112));REGS=q.REGS;POLICIES=['uniform','select']
CUTOFF=36.4150285018;HALF=q.G//2;VAR=q.VAR
def specs(v):
 sd=np.maximum(v.std(0),.05)
 out=[np.r_[np.zeros(4),p,p] for p in (.1,.35,.5,.65,.8,.9,.95)]
 for axis,slope,th,ends in itertools.product(range(3),(2.,6.),(0.,.5),((.1,.9),(.9,.1),(.2,.95))):
  w=np.zeros(3);w[axis]=slope/sd[axis];out.append(np.r_[w,-slope*th,ends])
 return np.array(out)
def design(sp,v,phi):
 g=b.sig(v@sp[:3]+sp[3]);a=sp[4]+(sp[5]-sp[4])*g
 return filt(a,np.column_stack([phi,g[:,None]*phi[:,:4]]))
def scores(a,x,y,n):
 return n*(y-a*x)**2/(VAR*(1+a*a))
def data_test(reg,seed,kind):
 v,y,z,a=d27.dataset('gated_hold' if reg=='strong_gated' else reg,seed,800,kind)
 if reg=='strong_gated':z=z*5
 return v,z,a
def selftest():
 r=np.random.default_rng(7);truth=r.uniform(.1,.9,100000)
 dx=r.normal(0,.1,len(truth));n=12
 x=dx+r.normal(0,np.sqrt(VAR/n),len(dx));y=truth*dx+r.normal(0,np.sqrt(VAR/n),len(dx))
 s=scores(truth,x,y,n);assert abs(s.mean()-1)<.02
 print('contrast score selftest passed',flush=True)
def trial(reg,seed,policy):
 rows,trace,energy=q.generate(reg,seed,policy)
 v=trace[:,:3];y=trace[:,3];phi=d27.features(v)
 cut=q.G*q.K*q.PRE*2*(q.L+1);split=cut+HALF*q.R*2*(q.L+1)
 cv=np.array([r[0] for r in rows]);xy=np.array([r[1][:,2:4].mean(0) for r in rows]);x,dy=xy.T
 n=np.array([len(r[1]) for r in rows]);truth=np.array([r[1][0,4] for r in rows])
 dx=np.array([r[1][:,0].mean() for r in rows])
 tests={k:data_test(reg,seed+2000+i*1000,k) for i,k in enumerate(('white','block'))}
 candidates=[]
 for j,sp in enumerate(specs(v[:cut])):
  z=design(sp,v[:split],phi[:split]);w=np.linalg.solve(z[:cut].T@z[:cut]+np.eye(z.shape[1])*1e-5,z[:cut].T@y[:cut])
  loss=np.mean((z[cut:]@w-y[cut:split])**2)/(q.VAR/2)
  ca=b.eval_gate(sp,cv);sc=scores(ca,x,dy,n)
  aerr={}
  for k,(tv,tz,ta) in tests.items():
   p=design(sp,tv,d27.features(tv))@w
   aerr[k+'_mse']=np.mean((p-tz)**2);aerr[k+'_gate']=np.sqrt(np.mean((b.eval_gate(sp,tv)-ta)**2))
  candidates.append(dict(regime=reg,seed=seed,policy=policy,candidate=j,pred_loss=loss,select_chi2=sc[:HALF].sum(),audit_chi2=sc[HALF:].sum(),
   select_reject=int(sc[:HALF].sum()>CUTOFF),audit_reject=int(sc[HALF:].sum()>CUTOFF),
   audit_noncentral=np.sum(n[HALF:]*(truth[HALF:]-ca[HALF:])**2*dx[HALF:]**2/(VAR*(1+ca[HALF:]**2))),
   spec=json.dumps(sp.tolist()),weights=json.dumps(w.tolist()),**aerr))
 pred=min(candidates,key=lambda r:r['pred_loss'])
 compatible=[c for c in candidates if not c['select_reject']]
 # Selection only: no audit or ground truth enters this decision.
 close=[c for c in compatible if c['pred_loss']<=pred['pred_loss']*1.02]
 models={'prediction':pred,'joint01':min(candidates,key=lambda r:r['pred_loss']+.1*r['select_chi2']/HALF),
  'joint1':min(candidates,key=lambda r:r['pred_loss']+r['select_chi2']/HALF),
  'guarded':min(close,key=lambda r:r['pred_loss']) if pred['select_reject'] and close else pred}
 oracle_sc=scores(truth,x,dy,n);wrong=np.where(truth<.5,.95,.1)
 wrong_sc=scores(wrong,x,dy,n)
 results=[]
 for m,c in models.items():
  results.append(dict(**c,method=m,changed=int(c['candidate']!=pred['candidate']),compatible_count=len(compatible),close_count=len(close),
   oracle_audit_chi2=oracle_sc[HALF:].sum(),wrong_audit_chi2=wrong_sc[HALF:].sum(),
   oracle_audit_reject=int(oracle_sc[HALF:].sum()>CUTOFF),wrong_audit_reject=int(wrong_sc[HALF:].sum()>CUTOFF),
   dx_rms=np.sqrt(np.mean(dx[HALF:]**2)),steps=len(trace),energy=energy))
 return results,candidates
def main():
 reg=sys.argv[1];out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False);selftest();start=time.monotonic()
 results=[];cs=[]
 for seed in SEEDS:
  for p in POLICIES:
   r,c=trial(reg,seed,p);results+=r;cs+=c
   print(reg,seed,p,[(x['method'],round(x['white_gate'],5),x['audit_reject'],x['changed']) for x in r],flush=True)
  d27.save(out,'details',results);d27.save(out,'candidates',cs)
 summary=[]
 for p in POLICIES:
  for m in ('prediction','joint01','joint1','guarded'):
   rr=[r for r in results if r['policy']==p and r['method']==m]
   summary.append(dict(regime=reg,policy=p,method=m,**{k:float(np.mean([r[k] for r in rr])) for k in rr[0] if k not in ('regime','seed','policy','method','spec','weights','candidate')}))
 d27.save(out,'summary',summary)
 (out/'config.json').write_text(json.dumps(dict(regime=reg,seeds=SEEDS,policies=POLICIES,candidates=len(cs)//(len(SEEDS)*len(POLICIES)),audit_contexts=HALF,cutoff=CUTOFF,elapsed_seconds=time.monotonic()-start,numpy=np.__version__),indent=2))
 print('DONE',reg,len(results),len(cs),flush=True)
if __name__=='__main__':main()
