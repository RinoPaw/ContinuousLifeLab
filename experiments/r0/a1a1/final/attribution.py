import pathlib,json,numpy as np,hashlib
from collections import deque
import sys
root=pathlib.Path(sys.argv[1])
p=root/'r0-a1-final-20261209';q=root/'r0-a1a1-observer-20261209'
rows=[]
for seed in range(160,168):
 fs=list(q.glob(f'history_32_16_{seed}_2_4_*'))+[q/f'log_2_{seed}.bin',q/f'flux_2_{seed}.bin']
 assert len(fs)==10
 for f in fs:assert f.read_bytes()==(p/f.name).read_bytes(),f.name
 e=np.fromfile(p/f'events_{seed}.bin',dtype='<u8').reshape(-1,8)
 counts=np.bincount(e[:,1].astype(int),minlength=4)
 ref=np.fromfile(p/f'flux_2_{seed}.bin',dtype='<u8').reshape(-1,10)
 outs=[]
 for fifo in (False,True):
  pools=[[deque() for k in range(4)] for i in range(1024)]
  out=[]
  for t,kind,i,j,k,uid,g,r in e.tolist():
   if kind==0:pools[j][k].append((t,uid,g,r,i))
   elif kind==1:pools[j][k].append(pools[i][k].popleft() if fifo else pools[i][k].pop())
   elif kind==2:
    if fifo:pools[i][k].popleft()
    else:pools[i][k].pop()
   elif kind==3:
    at,d,ag,ar,site=pools[j][k].popleft() if fifo else pools[j][k].pop()
    out.append((t,at,d,ag,ar,site,uid,g,r,j))
   else:raise AssertionError(kind)
  a=np.array(out,dtype='<u8')
  if not fifo:assert np.array_equal(a,ref)
  snap=np.fromfile(p/f'history_32_16_{seed}_2_4_1_786432.bin',dtype='<i4').reshape(1024,11)
  assert np.array_equal(np.array([[len(k) for k in s] for s in pools]),snap[:,6:10])
  outs.append(a)
 np.save(p/f'fifo_{seed}.npy',outs[1])
 d=np.abs(outs[1][:,5:6].astype(int)//32-outs[1][:,9:10].astype(int)//32)
 delta=np.column_stack((d,np.abs(outs[1][:,5].astype(int)%32-outs[1][:,9].astype(int)%32)))
 dist=np.sqrt((np.minimum(delta,32-delta)**2).sum(1))
 rows.append(dict(seed=seed,files_equal=len(fs),events=int(len(e)),counts=counts.tolist(),births=len(ref),same_donor=int(np.sum(outs[0][:,2]==outs[1][:,2])),same_species=int(np.sum(outs[0][:,3]==outs[1][:,3])),fifo_distance=float(dist.mean()),fifo_lag=float(np.mean((outs[1][:,0]-outs[1][:,1])/1024)),event_sha256=hashlib.sha256((p/f'events_{seed}.bin').read_bytes()).hexdigest()))
(p/'attribution.json').write_text(json.dumps(rows,indent=2))
print(json.dumps(rows))
