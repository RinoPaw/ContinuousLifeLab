import json,numpy as np
from pathlib import Path
import sys
p=Path(sys.argv[1]);sys.path.insert(0,str(p))
from fixture_observer import partition
from collections import Counter
rows=[]
for s in range(160,168):
 h=np.fromfile(p/f'log_2_{s}.bin',dtype='<u8').reshape(-1,8)
 f=np.fromfile(p/f'flux_2_{s}.bin',dtype='<u8').reshape(-1,10)
 ids={int(r[2]):int(r[3]) for r in h if r[1]!=2};b=h[(h[:,1]==1)&(h[:,0]<524288)];v=f[f[:,0]<524288]
 a=np.array([(ids[int(r[4])],int(r[3])) for r in b]);c=np.array([(ids[int(r[5])],int(r[3])) for r in b if r[5]])
 lab,_=partition([(v[:,5].astype(int),v[:,9].astype(int)),(a[:,0],a[:,1]),(c[:,0],c[:,1])],32)
 e=np.fromfile(p/f'events_{s}.bin',dtype='<u8').reshape(-1,8);e=e[(e[:,1]==0)&(e[:,0]>=393216)&(e[:,0]<524288)]
 ins=Counter();ext=Counter()
 for t,k,i,j,m,*_ in e.tolist():
  (ins if lab[i]==lab[j] else ext)[(int(j),int(m))]+=1
 choices=[]
 for g in np.unique(lab):
  common=[x for x in ins.keys()&ext.keys() if lab[x[0]]==g]
  cap=sum(min(ins[x],ext[x]) for x in common)
  choices.append((cap,int(g),common))
 cap,g,common=max(choices,key=lambda x:(x[0],-x[1]))
 rows.append(dict(seed=s,module=g,sites=int(np.sum(lab==g)),strata=len(common),matched_events_128=cap,internal=sum(ins[x] for x in common),external=sum(ext[x] for x in common),all_activation=len(e),expected_max_quench_64_half_dose=cap/4))
print(json.dumps(rows))
