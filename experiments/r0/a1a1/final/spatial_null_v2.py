import os,json,numpy as np
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from fixture_observer import partition,metric,dist
P=Path(__file__).resolve().parent
def layer(a,b,L,rng):
 n=L*L;d=dist(a,b,L);target=np.bincount(b,minlength=n).astype(float)
 sites=np.arange(n);allowed=(dist(a[:,None],sites[None,:],L)==d[:,None])&(target[None,:]>0)
 i,j=np.where(allowed);w=np.ones(n)
 assert np.all(np.bincount(i,minlength=len(a))>0)
 for iteration in range(1000):
  x=w[j];x=x/np.bincount(i,weights=x,minlength=len(a))[i]
  exp=np.bincount(j,weights=x,minlength=n)
  tv=np.abs(exp-target).sum()/(2*len(a))
  if tv<=.005:break
  w*=np.divide(target,exp,out=np.ones(n),where=exp>0)
 # Independent categorical draws for each observed source/distance row.
 cuts=np.r_[0,np.cumsum(np.bincount(i,minlength=len(a)))]
 draws=np.empty((99,len(a)),int)
 for k in range(len(a)):
  ix=slice(cuts[k],cuts[k+1]);pr=x[ix];draws[:,k]=rng.choice(j[ix],99,p=pr/pr.sum())
 assert np.all(dist(a[None,:],draws,L)==d[None,:])
 return draws,dict(expected_tv=float(tv),iterations=iteration+1,change=float(np.mean(draws!=b)),sample_tv=float(np.mean([np.abs(np.bincount(y,minlength=n)-target).sum()/(2*len(a)) for y in draws])))
def test(dis,hold,L,seed):
 labels,q=partition(dis,L);obs=metric(hold,labels);rng=np.random.default_rng(seed+630000)
 null=[];audit=[]
 for a,b in hold:
  z,v=layer(a,b,L,rng);audit.append(v);null.append(np.mean(labels[a][None,:]==labels[z],axis=1))
 z=np.mean(null,axis=0);valid=all(v['expected_tv']<=.02 and v['change']>=.1 for v in audit)
 return dict(q=q,obs=obs,gain=obs-float(z.mean()),p=(1+int(np.sum(z>=obs-1e-12)))/100,valid=valid,audit=audit)
def native(job):
 s,policy=job
 h=np.fromfile(P/f'log_2_{s}.bin',dtype='<u8').reshape(-1,8);ids={int(r[2]):int(r[3]) for r in h if r[1]!=2}
 b=h[h[:,1]==1];f=np.fromfile(P/f'flux_2_{s}.bin',dtype='<u8').reshape(-1,10) if policy=='LIFO' else np.load(P/f'fifo_{s}.npy')
 assert np.array_equal(b[:,2],f[:,6])
 a=np.array([(ids[int(r[4])],int(r[3])) for r in b]);c=np.array([(ids[int(r[5])],int(r[3])) for r in b if r[5]])
 z=b[:,0]<524288;w=b[b[:,5]!=0,0]<524288
 def pack(z,w):return [(f[z,5].astype(int),f[z,9].astype(int)),(a[z,0],a[z,1]),(c[w,0],c[w,1])]
 return dict(seed=s,policy=policy,**test(pack(z,w),pack(~z,~w),32,s))
def fixture(job):
 s,strength=job;rng=np.random.default_rng(s);L=32;n=L*L
 sites=np.arange(n);d=dist(sites[:,None],sites[None,:],L)
 labels=rng.integers(0,4,n);activity=rng.lognormal(0,.6,n)
 def block(counts):
  layers=[]
  for k,m in enumerate(counts):
   w=activity[:,None]*activity[None,:]*np.exp(-d/(.8 if k==0 else .3))
   if k==1:w*=d==1
   if k==2:w*=d==2
   if k==0:w*=d>0
   w*=np.where(labels[:,None]==labels[None,:],strength,1)
   ix=rng.choice(n*n,m,p=w.ravel()/w.sum());layers.append((ix//n,ix%n))
  return layers
 return dict(seed=s,strength=strength,**test(block([2400,2400,1700]),block([1300,1300,900]),L,s))
if __name__=='__main__':
 jobs=[(s,k) for s in range(160,168) for k in ('LIFO','FIFO')]
 with ProcessPoolExecutor(max_workers=24) as ex:
  rows=list(ex.map(native,jobs))
  (P/'spatial_native.json').write_text(json.dumps(rows,indent=2))
  print('native',json.dumps(rows),flush=True)
  fix=list(ex.map(fixture,[(85000+i,v) for v in (1,2,4,12) for i in range(50)]))
  (P/'spatial_fixtures.json').write_text(json.dumps(fix,indent=2))
  print('fixtures',[(v,sum(r['valid'] for r in fix if r['strength']==v),sum(r['valid'] and r['p']<=.05 for r in fix if r['strength']==v)) for v in (1,2,4,12)],flush=True)
