"""Run four fixed C2-X arms per development world."""
import subprocess,json,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
root=Path(__file__).resolve().parent
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run(job):
 seed,arm=job;d=root/str(seed)/arm;d.mkdir(parents=True)
 with (d/'run.csv').open('wb') as o,(d/'run.err').open('wb') as e:
  subprocess.run([str(root/'cx'),'32',str(seed),'0',arm,'1024','1'],cwd=d,stdout=o,stderr=e,check=True)
 (d/'manifest.json').write_text(json.dumps({p.name:digest(p) for p in sorted(d.iterdir()) if p.is_file()},indent=2)+'\n')
 return dict(seed=seed,arm=arm)
with ThreadPoolExecutor(max_workers=2) as pool:
 result=list(pool.map(run,[(s,a) for s in [261600,260900] for a in 'OIRX']))
(root/'execution.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
