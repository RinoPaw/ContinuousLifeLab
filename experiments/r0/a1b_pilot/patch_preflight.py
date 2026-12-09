import json,numpy as np,itertools
from pathlib import Path
from collections import Counter
import sys
p=Path(sys.argv[1])
def patch(i):return int(i)//32//8*4+int(i)%32//8
def role(g,r):
 r=int(r);a=r&3;b=4*((r>>3)&3)+((r>>6)&3);c=4*((r>>9)&3)+((r>>12)&3)
 return int(g),a,min(b,c),max(b,c)
def state(h,t):
 live={}
 for tick,k,u,i,pa,pb,g,r in h.tolist():
  if tick>=t:break
  if k==2:del live[u]
  else:live[u]=(i,role(g,r))
 return live
def tv(a,b):
 return sum(abs(a[k]/max(1,sum(a.values()))-b[k]/max(1,sum(b.values()))) for k in a.keys()|b.keys())/2
def gap(a,b):return abs(a-b)/max(1,(a+b)/2)
rows=[]
for s in range(160,168):
 h=np.fromfile(p/f'log_2_{s}.bin',dtype='<u8').reshape(-1,8)
 e=np.fromfile(p/f'events_{s}.bin',dtype='<u8').reshape(-1,8);e=e[e[:,1]==0]
 x=state(h,262144);y=state(h,524288)
 pre=[Counter() for _ in range(16)];hold=[Counter() for _ in range(16)]
 for t,k,i,j,m,*_ in e.tolist():
  if 262144<=t<524288:pre[patch(j)][m]+=1
  if 524288<=t<589824:hold[patch(j)][m]+=1
 roles=[];occ=[];sp=[]
 for k in range(16):
  old={r for i,r in x.values() if patch(i)==k}
  new={r for u,(i,r) in y.items() if patch(i)==k and u not in x}
  roles.append(len(old&new)/max(1,len(old)))
  v=[r[0] for i,r in y.values() if patch(i)==k];occ.append(len(v));sp.append(Counter(v))
 matches=[]
 for a,b in itertools.combinations(range(16),2):
  q=abs(roles[a]-roles[b])
  if gap(sum(pre[a].values()),sum(pre[b].values()))<=.1 and gap(occ[a],occ[b])<=.1 and tv(pre[a],pre[b])<=.15 and tv(sp[a],sp[b])<=.15:
   matches.append((q,a,b))
 good=sorted([m for m in matches if m[0]>=.15],key=lambda z:(-z[0],z[1],z[2]))
 r=dict(seed=s,matched=len(matches),qualified=len(good))
 if good:
  q,a,b=good[0];r.update(pair=[a,b],renewal_gap=q,pre=[sum(pre[i].values()) for i in (a,b)],hold=[sum(hold[i].values()) for i in (a,b)],hold_tv=tv(hold[a],hold[b]))
 rows.append(r)
print(json.dumps(rows))
