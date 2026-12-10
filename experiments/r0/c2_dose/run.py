"""Run prospective dose brackets, retaining immutable raw outputs."""
import hashlib,json,subprocess,os,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
root=Path(__file__).resolve().parent
old=root.parent/'c2-multiverse-20261210-v1'
exe=old/'c2'
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert digest(exe)=='2dfa873f16d341faba206729624ed021b13bdfd075de6163bdd0cc7d14ea1a41'
def run(job):
 seed,sign=job;ref=old/str(seed)
 p0=json.loads((ref/'calibration.json').read_text())['p']
 p=max(0,min(1,p0+sign*.06))
 d=root/str(seed)/('minus' if sign<0 else 'plus');d.mkdir(parents=True)
 with (d/'run.csv').open('wb') as o,(d/'run.err').open('wb') as e:
  subprocess.run([str(exe),'32',str(seed),'0','U','1024',str(p)],cwd=d,stdout=o,stderr=e,check=True)
 (d/'manifest.json').write_text(json.dumps({f.name:digest(f) for f in sorted(d.iterdir()) if f.is_file()},indent=2)+'\n')
 (d/'parameter.json').write_text(json.dumps(dict(seed=seed,sign=sign,p=p,p0=p0))+'\n')
 return dict(seed=seed,sign=sign,p=p)
with ThreadPoolExecutor(max_workers=2) as pool:
 result=list(pool.map(run,[(seed,s) for seed in range(260900,260908) for s in [-1,1]]))
(root/'execution.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
