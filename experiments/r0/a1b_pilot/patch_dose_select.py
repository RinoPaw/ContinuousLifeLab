import json,numpy as np
from pathlib import Path
import sys
p=Path(sys.argv[1])
q=p/'patch_dose';q.mkdir(exist_ok=False)
def tile(i):return i//32//8*4+i%32//8
def role(g,r):
 a=r&3;b=4*((r>>3)&3)+((r>>6)&3);c=4*((r>>9)&3)+((r>>12)&3)
 return (g,a,min(b,c),max(b,c))
def state(h,t):
 v={}
 for tt,k,u,i,pa,pb,g,r in h.tolist():
  if tt>=t:break
  if k==2:del v[u]
  else:v[u]=(i,role(g,r))
 return v
rows=[]
for s in range(160,168):
 h=np.fromfile(p/f'log_2_{s}.bin',dtype='<u8').reshape(-1,8)
 x,y=state(h,262144),state(h,524288)
 e=np.fromfile(p/f'events_{s}.bin',dtype='<u8').reshape(-1,8)
 a=e[(e[:,1]==0)&(e[:,0]>=262144)&(e[:,0]<524288)]
 counts=np.bincount([tile(int(j)) for j in a[:,3]],minlength=16)
 rr=[]
 for k in range(16):
  old={r for i,r in x.values() if tile(i)==k}
  new={r for u,(i,r) in y.items() if tile(i)==k and u not in x}
  rr.append(len(old&new)/max(1,len(old)))
 order=sorted(range(16),key=lambda k:(counts[k],k))
 rng=np.random.default_rng(93100+s)
 for a in range(2):
  v=sorted(order[8*a:8*a+8],key=lambda k:(rr[k],k))
  for b in range(2):
   k=int(rng.choice(v[b*4:b*4+4]));rows.append(dict(seed=s,tile=k,activity=a,renewal=b,count=int(counts[k]),role_renewal=rr[k]))
(q/'selection.json').write_text(json.dumps(rows,indent=2))
print(json.dumps(rows))
