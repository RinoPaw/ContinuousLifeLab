import csv,json,sys
from pathlib import Path
import numpy as np
def report(root):
 root=Path(root)
 for condition in ('stationary','recurring'):
  r=list(csv.DictReader((root/condition/'runs.csv').open()))
  tr=list(csv.DictReader((root/condition/'trace.csv').open()))
  print(condition,len(r),len(tr));seeds=sorted({x['seed'] for x in r if x['arm']=='multi'})
  d={(x['seed'],x['arm']):x for x in r}
  for arm in ('reset','bank','multi'):
   rr=[d[s,arm] for s in seeds]
   print(arm,'sum deaths',sum(int(x['deaths']) for x in rr),'zero',sum(int(x['deaths'])==0 for x in rr),
    *[(k,round(float(np.mean([float(x[k]) for x in rr])),5)) for k in ('mean_energy','cooked','process','hazard','misuse','material','changes','recalls','correct_multi_recalls','examined')])
   if condition=='recurring':
    windows=[]
    for s in seeds:
     v=d[s,arm];sw=json.loads(v['switches'])
     seg=[x for x in tr if x['seed']==s and x['arm']==arm]
     rr2=[x for t in sw[1:] for x in seg[t:t+100]]
     windows.append([np.mean([float(x['energy']) for x in rr2]),sum(int(x['dead']) for x in rr2),sum(x['event']=='cooked' for x in rr2)])
    print('recurrent first 100 ticks per phase',np.mean(windows,axis=0))
  for arm in ('bank','multi'):
   print(arm,'vs reset',[(k,sum(float(d[s,arm][k])*sign>float(d[s,'reset'][k])*sign for s in seeds)) for k,sign in [('deaths',-1),('mean_energy',1),('cooked',1)]])
  for s in seeds:
   print(s,[(a,d[s,a]['deaths'],d[s,a]['cooked'],d[s,a]['recalls'],d[s,a]['correct_multi_recalls']) for a in ('reset','bank','multi')])
if __name__=='__main__':report(sys.argv[1])
