"""Run predeclared 128-sweep engineering fixtures in a fresh directory."""
import csv,hashlib,json,struct,subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
root=Path(__file__).resolve().parent
old=root.parent/'c1-contacts-20261210-v1'/'contacts'
new=root/'selective'
assert hashlib.file_digest(old.open('rb'),'sha256').hexdigest()=='1858c8abe7aa44177d89024ead12fd805266654552445bb41eb8c237698959f8'
pairs=[(0,0),(2,2),(0,2),(2,0),(1,3),(3,1)]
jobs=[('refs/'+a,[str(old),'32','261600',a,'1','128']) for a in 'OIEF']
jobs += [('runs/O',[str(new),'32','261600','O','1','128','native','0','0'])]
for a in 'EF':
 for m in ['native','random']:
  for x,y in pairs:
   jobs.append((f'runs/{a}_{m}_{x}_{y}',[str(new),'32','261600',a,'1','128',m,str(x),str(y)]))
def run(job):
 name,cmd=job;d=root/name;d.mkdir()
 with (d/'run.csv').open('wb') as o,(d/'run.err').open('wb') as e:
  subprocess.run(cmd,cwd=d,stdout=o,stderr=e,check=True)
 return name
with ThreadPoolExecutor(max_workers=2) as pool:
 completed=list(pool.map(run,jobs))
def digest(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def csvrows(p):return list(csv.DictReader(p.open()))
checks=[]
for ref,dst in [('O','O'),('I','E_native_0_0'),('E','E_native_2_2'),('F','F_native_2_2')]:
 a=root/'refs'/ref;b=root/'runs'/dst
 names=[p.name for p in a.iterdir() if p.name!='contacts.csv']
 assert all(digest(a/f)==digest(b/f) for f in names),(ref,dst)
 x=csvrows(a/'contacts.csv');y=csvrows(b/'contacts.csv')
 assert len(x)==len(y) and all(r=={k:s[k] for k in r} for r,s in zip(x,y))
 checks.append(dict(ref=ref,dst=dst,files=len(names),contact_rows=len(x)))
maps=[];rows=[]
for name,_ in jobs:
 d=root/name;c=csvrows(d/'contacts.csv');m=csvrows(d/'metrics.csv')
 if name.startswith('runs/'):
  assert len(c)==len(m)==9
  if '_random_' in name:
   f=d/'face_map.bin';z=list(struct.iter_unpack('<II',f.read_bytes()))
   assert len(z)==40320 and len(set(x for x,y in z))==40320 and set(x for x,y in z)==set(y for x,y in z)
   assert all(sorted((g>>(3*i))&7 for i in range(8))==list(range(8)) for g,_ in z)
   maps.append(digest(f))
  for r in c:
   for k in range(3):
    assert int(r['available'+str(k)])==int(r['on_offer'+str(k)])+int(r['off_offer'+str(k)])
   assert int(r['contact_energy'])+int(r['contact_heat'])==0
   assert int(r['formed'])==int(r['broken'])+int(r['forced'])+int(r['bonds'])
  rows.append(dict(run=name,contacts=c[-1],metrics=m[-1]))
 manifest={f.name:digest(f) for f in sorted(d.iterdir()) if f.is_file() and f.name!='manifest.json'}
 (d/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
assert len(maps)==12 and len(set(maps))==1
result=dict(completed=completed,regression=checks,map_sha256=maps[0],random_maps=len(maps),rows=rows)
(root/'smoke_results.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(runs=len(completed),regression=checks,map_sha256=maps[0],random_maps=len(maps),samples=len(rows)*9,raw_results_sha256=digest(root/'smoke_results.json'))))
