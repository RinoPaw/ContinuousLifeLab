"""Descriptive paired metrics from raw experiment records."""
import csv,json,sys
from pathlib import Path
import numpy as np
def main(root):
 root=Path(root)
 for cond in ('stationary','recurring'):
  rs=list(csv.DictReader((root/cond/'runs.csv').open()));ts=list(csv.DictReader((root/cond/'trace.csv').open()))
  assert len(rs)==18 and len(ts)==32400,(cond,len(rs),len(ts))
  print(cond)
  for arm in ('baseline','reset','bank'):
   a=[x for x in rs if x['arm']==arm]
   assert len(a)==6
   print(arm,{k:round(np.mean([float(x[k]) for x in a]),4) for k in ('deaths','mean_energy','cooked','process','hazard','misuse','material','changes','recalls')},'zero_death',sum(int(x['deaths'])==0 for x in a))
   delays=[]
   for x in a:
    switches=json.loads(x['switches']);detections=json.loads(x['detections'])
    for i,t in enumerate(switches):
     hits=[s-t for s,_ in detections if t<s<=(switches[i+1] if i+1<len(switches) else 1800)]
     if hits:delays.append(min(hits))
   if delays:print('detection',len(delays),'mean',np.mean(delays),'range',min(delays),max(delays))
  d={(x['seed'],x['arm']):x for x in rs}
  for arm in ('reset','bank'):
   print(arm,'wins vs baseline', {k:sum(float(d[s,arm][k])*sign>float(d[s,'baseline'][k])*sign for s in sorted({x['seed'] for x in rs})) for k,sign in [('deaths',-1),('mean_energy',1),('cooked',1)]})
if __name__=='__main__':main(sys.argv[1])
