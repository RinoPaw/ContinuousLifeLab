from pathlib import Path
import subprocess,csv,json,hashlib
from concurrent.futures import ThreadPoolExecutor
root=Path(__file__).resolve().parent
def digest(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def run(job):
 arm,p=job;d=root/'runs'/arm;d.mkdir()
 with (d/'run.csv').open('wb') as o,(d/'run.err').open('wb') as e:
  subprocess.run([str(root/'c2'),'32','261600','0',arm,'1024',str(p)],cwd=d,stdout=o,stderr=e,check=True)
 (d/'manifest.json').write_text(json.dumps({f.name:digest(f) for f in sorted(d.iterdir()) if f.is_file()},indent=2)+'\n')
 return arm
run(('I',1))
rows={int(r['sweep']):r for r in csv.DictReader((root/'runs/I/joins.csv').open())}
n=int(rows[512]['offered'])-int(rows[384]['offered']);k=int(rows[512]['linked_offer'])-int(rows[384]['linked_offer'])
assert n>0
p=k/n
(root/'calibration.json').write_text(json.dumps(dict(n=n,k=k,p=p),indent=2)+'\n')
with ThreadPoolExecutor(max_workers=2) as pool:
 completed=list(pool.map(run,[('O',1),('B',1),('U',p)]))
print(json.dumps(dict(calibration=dict(n=n,k=k,p=p),completed=['I']+completed)))
