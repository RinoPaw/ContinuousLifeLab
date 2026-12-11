import os,json,time,statistics
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from run import run
if __name__=='__main__':
 jobs=[(L,4,g,s,10000*L*L,2000*L*L) for L in (6,12,18) for g in (0,1) for s in range(8201,8205)]
 t=time.perf_counter()
 with ProcessPoolExecutor(max_workers=24) as e:rr=list(e.map(run,jobs))
 Path('raw.json').write_text(json.dumps(rr,indent=2))
 out=[]
 for L in (6,12,18):
  for g in (0,1):
   r=[x for x in rr if x['L']==L and x['gamma']==g]
   m=[{k:statistics.mean(b[k] for b in x['blocks']) for k in x['blocks'][0]} for x in r]
   out.append(dict(N=L*L,gamma=g,means={k:statistics.mean(x[k] for x in m) for k in m[0]},coarse=[x['coarse'] for x in m],accepted=sum(x['accepted'] for x in r),births=sum(x['born'] for x in r),deaths=sum(x['dead'] for x in r)))
 print(json.dumps(dict(workers=24,wall_seconds=time.perf_counter()-t,total_attempts=sum(x['steps'] for x in rr),results=out)))

