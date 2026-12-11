import json,time,statistics
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from model import run
if __name__=='__main__':
 jobs=[(12,4,g,s,v) for g in (0,1) for v in (1,4) for s in range(8401,8407)]
 t=time.perf_counter()
 with ProcessPoolExecutor(max_workers=24) as e:res=list(e.map(run,jobs))
 Path('raw.json').write_text(json.dumps(res,indent=2))
 out=[]
 for g in (0,1):
  for v in (1,4):
   rs=[r for r in res if r['gamma']==g and r['v']==v]
   surv=[r['blocks'][-1]['old']/r['initial']['material'] for r in rs]
   bs=[r['blocks'][-1]['oldbound']/r['initial']['bound'] for r in rs]
   co=[statistics.mean(b['coarse'] for b in r['blocks']) for r in rs]
   out.append(dict(gamma=g,v=v,survival=surv,bound_survival=bs,pass90=sum(a<=.1 and b<=.1 for a,b in zip(surv,bs)),edge_survival=[r['blocks'][-1]['oldedge'] for r in rs],coarse=co,means={k:statistics.mean(b[k] for r in rs for b in r['blocks']) for k in ('occupancy','active','bonds','channel','coarse')},removed=[r['blocks'][-1]['rem'] for r in rs],born=[r['blocks'][-1]['born'] for r in rs]))
 print(json.dumps(dict(workers=24,wall_seconds=time.perf_counter()-t,total_attempts=sum(r['steps'] for r in res),results=out)))

