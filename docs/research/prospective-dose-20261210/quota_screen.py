import json,numpy as np
from pathlib import Path
import sys
rows=json.loads(Path(sys.argv[1]).read_text())
def allocate(cap,Q):
    v=cap.ravel();q=np.zeros_like(v)
    for _ in range(min(Q,int(v.sum()))):
        q[int(np.argmax(np.where(q<v,v/(q+1),-1)))]+=1
    return q
def one(w,Q,k):
    out=[]
    for a,b in zip(*w['windows']):
        arr=lambda x,key:np.array(x[key]).reshape(8//k,k,16).sum(axis=1).ravel()
        d=np.minimum(arr(a,'target_by_product'),arr(a,'control_by_product'))
        t=arr(b,'target_by_product');c=arr(b,'control_by_product');q=allocate(d,Q)
        out.append([int(q.sum()),int(np.minimum(q,t).sum()),int(np.minimum(q,c).sum()),int(np.minimum(q,np.minimum(t,c)).sum())])
    return np.array(out)
out=[]
for arm in ('N','B'):
 for w in (16,32):
  ws=[r['scales'][w==32] for r in rows if r['arm']==arm]
  for k in (1,2,4,8):
   for Q in (8,16,24,32):
    z=np.stack([one(x,Q,k) for x in ws]); pair=z[:,:,3].min(axis=1)
    out.append(dict(arm=arm,width=w,block_sweeps=k*64,quota=Q,n=len(ws),fundable=int(sum(z[:,:,0].min(axis=1)==Q)),full=int(sum(pair==Q)),half=int(sum(pair>=Q/2)),median=float(np.median(pair)),mean_imbalance=float(np.mean(np.abs(z[:,:,1]-z[:,:,2])))))
print(json.dumps(out,separators=(',',':')))
