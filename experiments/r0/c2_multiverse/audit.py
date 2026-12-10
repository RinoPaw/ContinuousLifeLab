"""Run existing C2-L replay audit per world and summarize paired outcomes."""
import json,subprocess,sys,os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
root=Path(__file__).resolve().parent
def world(seed):
 d=root/str(seed)
 env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
 with (d/'audit.stdout').open('wb') as o,(d/'audit.stderr').open('wb') as e:
  subprocess.run([sys.executable,str(root/'audit_c2.py'),str(d)],stdout=o,stderr=e,env=env,check=True)
 r=json.loads((d/'results.json').read_text())
 return dict(seed=seed,**{k:v for k,v in r.items() if k!='rows'},rows=[{k:v for k,v in x.items() if k!='samples'} for x in r['rows']])
with ThreadPoolExecutor(max_workers=2) as pool:
 worlds=list(pool.map(world,range(260900,260908)))
(root/'summary.json').write_text(json.dumps(worlds,indent=2)+'\n')
print(json.dumps(worlds,separators=(',',':')))
