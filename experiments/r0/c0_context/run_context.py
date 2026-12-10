"""Run C0 common-history comparisons, preserving all raw files."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess,hashlib,json
root=Path(__file__).resolve().parent
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run(job):
 L,name,mode=job
 d=root/'runs'/f'{L}_{name}'
 d.mkdir()
 with (d/'run.csv').open('wb') as o,(d/'run.err').open('wb') as e:
  subprocess.run([str(root/'context'),str(L),'261600','0',str(mode)],cwd=d,stdout=o,stderr=e,check=True)
 manifest={p.name:digest(p) for p in sorted(d.iterdir()) if p.is_file()}
 (d/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 return {'size':L,'arm':name,'mode':mode,'files':len(manifest)}
jobs=[(L,name,mode) for L in [32,64] for name,mode in [('S',2),('C',1),('J',3)]]
with ThreadPoolExecutor(max_workers=2) as pool:
 rows=list(pool.map(run,jobs))
print(json.dumps(rows,separators=(',',':')))
