import json,numpy as np
from pathlib import Path
from fixture_observer import analyze
from concurrent.futures import ProcessPoolExecutor
p=Path(__file__).resolve().parent
def one(job):
 seed,policy=job
 f=np.fromfile(p/f'flux_2_{seed}.bin',dtype='<u8').reshape(-1,10) if policy=='LIFO' else np.load(p/f'fifo_{seed}.npy')
 h=np.fromfile(p/f'log_2_{seed}.bin',dtype='<u8').reshape(-1,8)
 ids={int(r[2]):int(r[3]) for r in h if r[1]!=2}
 b=h[h[:,1]==1];assert np.array_equal(f[:,6],b[:,2])
 a=np.array([(ids[int(r[4])],int(r[3])) for r in b])
 c=np.array([(ids[int(r[5])],int(r[3])) for r in b if r[5]])
 t=512*1024;z=b[:,0]<t;w=b[b[:,5]!=0,0]<t
 def pack(mask,cmask):
  return [(f[mask,5].astype(int),f[mask,9].astype(int)),(a[mask,0],a[mask,1]),(c[cmask,0],c[cmask,1])]
 dis=pack(z,w);hold=pack(~z,~w)
 return dict(seed=seed,policy=policy,counts=[len(x[0]) for x in hold],**analyze(dis,hold,32,seed))
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=16) as ex:rows=list(ex.map(one,[(s,k) for s in range(160,168) for k in ('LIFO','FIFO')]))
 (p/'native_graph.json').write_text(json.dumps(rows,indent=2))
 print(json.dumps(rows))
