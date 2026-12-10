import os,subprocess,json,hashlib,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
root=Path(__file__).resolve().parent
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run(job):
 seed,arm=job;d=root/'runs'/f'{seed}_{arm}';d.mkdir(parents=True)
 exe='scale.exe' if arm=='O' else 'motif.exe'
 args=[str(root/exe),'32',str(seed),'0']+([] if arm=='O' else [arm])
 with (d/'run.csv').open('wb') as o,(d/'run.err').open('wb') as e:subprocess.run(args,cwd=d,stdout=o,stderr=e,check=True)
 files={f.name:digest(f) for f in sorted(d.iterdir()) if f.is_file()}
 (d/'manifest.json').write_text(json.dumps(files,indent=2)+'\n')
 return dict(seed=seed,arm=arm,files=len(files))
a=run((261600,'O'));b=run((261600,'N'))
ref=root/'runs/261600_O';new=root/'runs/261600_N'
assert json.loads((ref/'manifest.json').read_text())==json.loads((new/'manifest.json').read_text())
with ThreadPoolExecutor(max_workers=int(sys.argv[1])) as pool:
 result=list(pool.map(run,[(s,a) for s in range(260900,260908) for a in 'MHD']))
(root/'execution.json').write_text(json.dumps(dict(regression=a,completed=result),indent=2)+'\n')
print(json.dumps(dict(regression=a,completed=result),separators=(',',':')))
