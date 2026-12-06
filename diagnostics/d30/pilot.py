"""D30 follow-up: observable pilot selection and regularized repeated-pair IV."""
import sys,json,time
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from diagnostics.d30 import benchmark as b
from diagnostics.d27 import benchmark as d27
R=12;PILOTS=4;PRE=3;G=b.G;L=b.L
def directions(r,target):
 out=[]
 def norm(x):
  z=b.NULL@x;return z/max(np.linalg.norm(z),1e-12)
 for k in range(PILOTS):
  low=np.repeat(r.normal(size=L//4),4)
  high=r.normal(size=L)
  if k==0:d1,d2=norm(low),norm(high)
  elif k==1:d1,d2=norm(low),-norm(low)
  elif k==2:d1,d2=norm(low),norm(np.repeat(r.normal(size=L//8),8))
  else:d1,d2=norm(high),norm(r.normal(size=L))
  ds=np.stack([d1,d2])
  bound=np.abs(b.RIGHT@target)+np.abs(b.RIGHT)@b.DECAY
  amp=min(3.6,np.min((.98-bound)[None,:]/(np.abs(ds)+1e-12)))
  assert amp>0
  out.append(ds*amp)
 return np.array(out)
def generate(reg,seed,policy):
 rng,nr=d27.rngs(seed+10000);order_rng=np.random.default_rng(seed+11000);select_rng=np.random.default_rng(seed+12000)
 f=l=s=0.;records=[];ener=0.;steps=0;choices=[];pilots=[]
 for j in range(G):
  target=b.W@(.45*rng.uniform(-1,1,L)+rng.uniform(-.32,.32))
  ds=directions(rng,target);probe=rng.uniform(-1,1)
  def pair(k):
   nonlocal f,l,s,ener,steps
   vals={}
   for side in order_rng.permutation([0,1]):
    us=b.RIGHT@(target-b.DECAY*[f,l])+ds[k,side]
    assert max(abs(us))<=1 and max(abs(b.W@us+b.DECAY*[f,l]-target))<1e-10
    for u in us:
     f=.65*f+.35*u;l=.93*l+.07*u;s,a=b.plant(reg,f,l,u,s)
     # Single observation per tick, unused except the last one.
     y0=s+nr.normal(0,b.NOISE);ener+=u*u;steps+=1
    old=s;f=.65*f+.35*probe;l=.93*l+.07*probe;s,a=b.plant(reg,f,l,probe,s)
    y1=s+nr.normal(0,b.NOISE);ener+=probe*probe;steps+=1
    vals[side]=np.array([old,s,y0,y1,f,l,a])
   pos,neg=vals[0],vals[1];d=pos-neg
   assert max(abs(d[4:]))<1e-10 and abs(d[1]-pos[6]*d[0])<1e-10
   return np.r_[d[:4],pos[6]],np.r_[pos[4:6],probe]
  pre=np.array([[pair(k)[0] for _ in range(PRE)] for k in range(PILOTS)])
  scores=np.abs(pre[:,:,2].mean(1));uniform=int(select_rng.integers(PILOTS))
  k=int(np.argmax(scores)) if policy=='pilot' else uniform
  rr=[];v=None
  for _ in range(R):
   x,v=pair(k);rr.append(x)
  records.append((v,np.array(rr)));choices.append(k);pilots.append(scores)
 return np.array([x[0] for x in records]),np.array([x[1] for x in records]),np.array(choices),np.array(pilots),ener/steps,steps
def cvfit(v,r,method):
 grid,sd=b.candidates(v);x=v/sd;A,B=b.moments(r,method)
 g=b.sig(x@grid[:,:3].T+grid[:,3]);h=1-g
 def fit(i,idx,lam):
  a,c=h[idx,i],g[idx,i];aa,bb=A[idx],B[idx];p=lam*np.sum(np.abs(aa))
  return b.bounded(np.sum(aa*a*a)+p,np.sum(aa*a*c)-p,np.sum(aa*c*c)+p,np.sum(bb*a),np.sum(bb*c))[1]
 best=None;ids=np.arange(len(v))
 for i in range(len(grid)):
  for lam in (0.,.01,.1,1.):
   loss=0
   for fold in range(4):
    tr=ids%4!=fold;va=~tr;ends=fit(i,tr,lam)
    p=h[va,i]*ends[0]+g[va,i]*ends[1]
    loss+=np.sum(A[va]*p*p-2*B[va]*p)
   if best is None or loss<best[0]:best=(loss,i,lam)
 _,i,lam=best;ends=fit(i,np.ones(len(v),bool),lam);t=grid[i]
 return np.r_[t[:3]/sd,t[3],ends],lam
SEEDS=list(range(900,912))
def run_seed(reg,seed,policy):
 v,r,choices,pilot,energy,steps=generate(reg,seed,policy)
 test=b.test_inputs(seed);truth=b.true_gate(reg,test);A,B=b.moments(r,'iv')
 rows=[];groups=[]
 for method in ('oracle','mean_ols','iv','cv_mean_ols','cv_iv'):
  if method.startswith('cv_'):sp,lam=cvfit(v,r,method[3:])
  else:sp,lam=b.gate_fit(v,r,method),-1.
  pred=b.eval_gate(sp,test);e=(pred-truth)**2
  rows.append(dict(regime=reg,seed=seed,policy=policy,method=method,steps=steps,white_rmse=np.sqrt(e[:800].mean()),block_rmse=np.sqrt(e[800:].mean()),gate_rmse=np.sqrt(e.mean()),dx_rms=np.sqrt(np.mean(r[:,:,0]**2)),mean_snr=np.mean(r[:,:,0].mean(1)**2)/(2*b.NOISE**2/R),iv_positive_fraction=np.mean(A>0),energy=energy,penalty=lam,spec=json.dumps(sp.tolist())))
 for j in range(G):
  groups.append(dict(regime=reg,seed=seed,policy=policy,group=j,choice=choices[j],pilot_scores=json.dumps(pilot[j].tolist()),true_dx_rms=np.sqrt(np.mean(r[j,:,0]**2)),obs_dx_mean=r[j,:,2].mean(),true_gate=r[j,0,4],f=v[j,0],l=v[j,1],u=v[j,2]))
 return rows,groups
def main():
 reg=sys.argv[1];out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False);start=time.monotonic()
 rows=[];groups=[]
 for seed in SEEDS:
  for policy in ('uniform','pilot'):
   rr,gg=run_seed(reg,seed,policy);rows+=rr;groups+=gg
   print(reg,seed,policy,'dx',round(rr[0]['dx_rms'],5),[(x['method'],round(x['white_rmse'],5)) for x in rr],flush=True)
  d27.save(out,'details',rows);d27.save(out,'groups',groups)
 summary=[]
 for policy in ('uniform','pilot'):
  for method in ('oracle','mean_ols','iv','cv_mean_ols','cv_iv'):
   rr=[x for x in rows if x['policy']==policy and x['method']==method]
   summary.append(dict(regime=reg,policy=policy,method=method,**{k:float(np.mean([r[k] for r in rr])) for k in rr[0] if k not in ('regime','seed','policy','method','spec')}))
 d27.save(out,'summary',summary)
 (out/'config.json').write_text(json.dumps(dict(regime=reg,seeds=SEEDS,pilot_candidates=PILOTS,pilot_repeats=PRE,estimation_repeats=R,groups=G,steps=G*(PILOTS*PRE+R)*2*(L+1),elapsed_seconds=time.monotonic()-start),indent=2))
 print('DONE',reg,len(rows),len(groups),flush=True)
if __name__=='__main__':main()
