import json,numpy as np,itertools
from pathlib import Path
from collections import Counter
import sys
p=Path(sys.argv[1])
def patch(i):return int(i)//32//8*4+int(i)%32//8
rows=[]
for s in range(160,168):
 e=np.fromfile(p/f'events_{s}.bin',dtype='<u8').reshape(-1,8);e=e[e[:,1]==0]
 f=np.fromfile(p/f'flux_2_{s}.bin',dtype='<u8').reshape(-1,10);q=np.load(p/f'fifo_{s}.npy')
 train={};pre=Counter();hold=Counter();counts=Counter()
 for t,kind,i,j,m,uid,g,r in e.tolist():
  if patch(i)!=patch(j):continue
  k=(patch(i),m,g)
  if 131072<=t<393216:train[t]=k;counts[k]+=1
  elif 393216<=t<524288:pre[k]+=1
  elif 524288<=t<589824:hold[k]+=1
 used=[]
 for a in (f,q):
  c=Counter()
  for t,at,uid,g,r,i,child,cg,cr,j in a.tolist():
   if t<524288 and at in train and patch(i)==patch(j):c[train[at]]+=1
  used.append(c)
 candidates=[]
 for a,b in itertools.combinations(sorted(counts),2):
  if a[:2]!=b[:2] or min(counts[a],counts[b])<20 or min(pre[a],pre[b])<10:continue
  if abs(pre[a]-pre[b])/((pre[a]+pre[b])/2)>.2:continue
  d=[c[a]/counts[a]-c[b]/counts[b] for c in used]
  if min(abs(x) for x in d)>=.15 and d[0]*d[1]>0:
   candidates.append((min(abs(x) for x in d),a,b,d))
 candidates.sort(key=lambda x:(-x[0],x[1],x[2]))
 r=dict(seed=s,qualified=len(candidates))
 if candidates:
  d,a,b,g=candidates[0]
  r.update(channels=[a,b],utilization_gap=g,training=[counts[a],counts[b]],pre=[pre[a],pre[b]],hold=[hold[a],hold[b]])
 rows.append(r)
print(json.dumps(rows))
