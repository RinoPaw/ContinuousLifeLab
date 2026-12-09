import json,numpy as np
from pathlib import Path
from collections import Counter
import sys
p=Path(sys.argv[1]);sys.path.insert(0,str(p))
from fixture_observer import partition
def role(g,r):
 r=int(r);a=r&3;b=4*((r>>3)&3)+((r>>6)&3);c=4*((r>>9)&3)+((r>>12)&3)
 return int(g)*1024+a*256+min(b,c)*16+max(b,c)
def state_at(h,t):
 live={}
 for tick,k,u,i,pa,pb,g,r in h.tolist():
  if tick>=t:break
  if k==2:del live[u]
  else:live[u]=(i,role(g,r))
 return live
out=[]
for s in range(160,168):
 h=np.fromfile(p/f'log_2_{s}.bin',dtype='<u8').reshape(-1,8);f=np.fromfile(p/f'flux_2_{s}.bin',dtype='<u8').reshape(-1,10)
 ids={int(r[2]):int(r[3]) for r in h if r[1]!=2};b=h[(h[:,1]==1)&(h[:,0]<524288)];v=f[f[:,0]<524288]
 a=np.array([(ids[int(r[4])],int(r[3])) for r in b]);c=np.array([(ids[int(r[5])],int(r[3])) for r in b if r[5]])
 lab,_=partition([(v[:,5].astype(int),v[:,9].astype(int)),(a[:,0],a[:,1]),(c[:,0],c[:,1])],32)
 e=np.fromfile(p/f'events_{s}.bin',dtype='<u8').reshape(-1,8)
 def count(lo,hi):
  ins,ext=Counter(),Counter()
  for t,k,i,j,m,*_ in e[(e[:,1]==0)&(e[:,0]>=lo)&(e[:,0]<hi)].tolist():
   (ins if lab[i]==lab[j] else ext)[(j,m)]+=1
  return ins,ext
 ins,ext=count(393216,524288);cs=[]
 for g in np.unique(lab):
  common=[x for x in ins.keys()&ext.keys() if lab[x[0]]==g]
  cs.append((sum(min(ins[x],ext[x]) for x in common),int(g),common))
 _,g,common=max(cs,key=lambda x:(x[0],-x[1]));ii,ee=count(524288,589824)
 r=dict(seed=s,module=g,held64_internal=sum(ii[x] for x in common),held64_external=sum(ee[x] for x in common),held64_matched=sum(min(ii[x],ee[x]) for x in common),arms={})
 initial={u:v for u,v in state_at(h,524288).items() if lab[v[0]]==g};roles=set(v[1] for v in initial.values())
 for arm in (0,4):
  hh=np.fromfile(p/'physical_pilot'/str(arm)/f'log_2_{s}.bin',dtype='<u8').reshape(-1,8)
  assert state_at(hh,524288)==state_at(h,524288)
  rr=[]
  for t in range(32,257,32):
   live={u:v for u,v in state_at(hh,524288+t*1024).items() if lab[v[0]]==g}
   newroles=set(v[1] for u,v in live.items() if u not in initial)
   bb=hh[(hh[:,1]==1)&(hh[:,0]>=524288+(t-32)*1024)&(hh[:,0]<524288+t*1024)]
   rr.append(dict(t=t,initial_survival=len(initial.keys()&live.keys())/max(1,len(initial)),occupancy=len(live),initial_roles_present=len(roles&set(v[1] for v in live.values()))/max(1,len(roles)),initial_roles_by_new=len(roles&newroles)/max(1,len(roles)),local_births=int(sum(lab[int(x[3])]==g for x in bb))))
  r['arms'][str(arm)]=rr
 r['initial_occupancy']=len(initial);r['initial_roles']=len(roles);out.append(r)
print(json.dumps(out,separators=(',',':')))
