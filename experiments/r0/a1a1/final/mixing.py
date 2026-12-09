import json,numpy as np
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from fixture_observer import dist
p=Path(__file__).resolve().parent
def run(seed):
 f=np.fromfile(p/f'flux_2_{seed}.bin',dtype='<u8').reshape(-1,10)
 h=np.fromfile(p/f'log_2_{seed}.bin',dtype='<u8').reshape(-1,8)
 ids={int(r[2]):int(r[3]) for r in h if r[1]!=2}
 b=h[(h[:,1]==1)&(h[:,0]>=524288)]
 f=f[f[:,0]>=524288]
 a=np.array([(ids[int(r[4])],int(r[3])) for r in b])
 c=np.array([(ids[int(r[5])],int(r[3])) for r in b if r[5]])
 layers=[(f[:,5].astype(int),f[:,9].astype(int)),(a[:,0],a[:,1]),(c[:,0],c[:,1])]
 result=[]
 for li,(a,b) in enumerate(layers):
  orig=b.copy();d=dist(a,b,32);rng=np.random.default_rng(490000+seed*3+li);m=[]
  for k in range(1,2401):
   o=rng.permutation(len(a));i=o[:len(a)//2];j=o[len(a)//2:2*(len(a)//2)]
   ok=(dist(a[i],b[j],32)==d[i])&(dist(a[j],b[i],32)==d[j])&(b[i]!=b[j])
   i,j=i[ok],j[ok];b[i],b[j]=b[j].copy(),b[i].copy()
   if k in (24,240,2400):
    assert np.array_equal(d,dist(a,b,32))
    assert np.array_equal(np.bincount(orig,minlength=1024),np.bincount(b,minlength=1024))
    m.append(float(np.mean(orig!=b)))
  result.append(m)
 return dict(seed=seed,layer_mix=result)
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=8) as ex:rows=list(ex.map(run,range(160,168)))
 (p/'mixing.json').write_text(json.dumps(rows,indent=2));print(json.dumps(rows))
