"""Replicate approved C2-L with eight development seed blocks."""
from pathlib import Path
import csv,hashlib,json,subprocess
from concurrent.futures import ThreadPoolExecutor
root=Path(__file__).resolve().parent
exe=root/'c2'
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert digest(exe)=='2dfa873f16d341faba206729624ed021b13bdfd075de6163bdd0cc7d14ea1a41'
def world(seed):
 w=root/str(seed);w.mkdir();(w/'runs').mkdir()
 def run(arm,p):
  d=w/'runs'/arm;d.mkdir()
  with (d/'run.csv').open('wb') as o,(d/'run.err').open('wb') as e:
   subprocess.run([str(exe),'32',str(seed),'0',arm,'1024',str(p)],cwd=d,stdout=o,stderr=e,check=True)
  (d/'manifest.json').write_text(json.dumps({f.name:digest(f) for f in sorted(d.iterdir()) if f.is_file()},indent=2)+'\n')
 run('I',1)
 rows={int(r['sweep']):r for r in csv.DictReader((w/'runs/I/joins.csv').open())}
 n=int(rows[512]['offered'])-int(rows[384]['offered']);k=int(rows[512]['linked_offer'])-int(rows[384]['linked_offer'])
 assert n>0
 cal=dict(n=n,k=k,p=k/n)
 (w/'calibration.json').write_text(json.dumps(cal,indent=2)+'\n')
 for arm in ['O','B','U']:run(arm,cal['p'] if arm=='U' else 1)
 return dict(seed=seed,calibration=cal,arms=['I','O','B','U'])
with ThreadPoolExecutor(max_workers=2) as pool:
 result=list(pool.map(world,range(260900,260908)))
(root/'execution.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
