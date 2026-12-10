"""Audit one predeclared seed block; no modification of reference traces."""
import json,os,subprocess,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
root=Path(__file__).resolve().parent
old=root.parent/'c2-multiverse-20261210-v1'
def run(d):
 par=json.loads((d/'parameter.json').read_text())
 env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
 with (d/'audit.stdout').open('wb') as o,(d/'audit.stderr').open('wb') as e:
  subprocess.run([sys.executable,str(root/'audit_dose.py'),str(d),str(old/str(par['seed'])),str(par['p'])],stdout=o,stderr=e,env=env,check=True)
 v=json.loads((d/'results.json').read_text())
 assert len(v['rows'])==1
 return dict(**par,**{k:v[k] for k in ['legacy_files','prefix','prefix_snapshots']},row={k:x for k,x in v['rows'][0].items() if k!='samples'})
seeds=[int(x) for x in sys.argv[1:]]
assert seeds and all(260900<=x<=260907 for x in seeds)
with ThreadPoolExecutor(max_workers=2) as pool:
 rows=list(pool.map(run,[root/str(seed)/name for seed in seeds for name in ['minus','plus']]))
for seed in seeds:
 (root/str(seed)/'summary.json').write_text(json.dumps([r for r in rows if r['seed']==seed],indent=2)+'\n')
print(json.dumps(rows,separators=(',',':')))
