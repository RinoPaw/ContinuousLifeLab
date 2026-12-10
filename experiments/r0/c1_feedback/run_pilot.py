"""Execute the frozen four-arm development experiment; never overwrite trajectories."""
from pathlib import Path
import csv,json,hashlib,subprocess
from concurrent.futures import ThreadPoolExecutor
root=Path(__file__).resolve().parent
def digest(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def rows(p):return list(csv.DictReader(p.open()))
ref=root.parent/'c1-selective-20261210-v1'/'runs'/'F_native_0_2'
short=root/'short'
legacy=[p.name for p in ref.iterdir() if p.name not in ('manifest.json','run.csv')]
assert all(digest(ref/f)==digest(short/f) for f in legacy)
orig=rows(ref/'run.csv');new=rows(short/'run.csv')
assert orig==[x for x in new if int(x['t'])!=64*1024]
assert (short/'reference_field.bin').stat().st_size==128*4096
print('short regression',len(legacy),'files and',len(orig),'snapshot rows',flush=True)
def run(arm,arg):
 d=root/'runs'/arm;d.mkdir()
 cmd=[str(root/'feedback'),'32','261600','F','1','2048','native','0','2',arm,'1024',arg]
 with (d/'run.csv').open('wb') as o,(d/'run.err').open('wb') as e:subprocess.run(cmd,cwd=d,stdout=o,stderr=e,check=True)
 return arm
run('S','-')
s=root/'runs'/'S'
assert (s/'reference_field.bin').stat().st_size==2048*4096
c={int(r['sweep']):r for r in rows(s/'contacts.csv')}
diff=lambda k:int(c[1024][k])-int(c[960][k])
u=diff('active_pass')/diff('active_try')
cal=dict(uniform_pass=u,pass_count=diff('active_pass'),try_count=diff('active_try'),reference_sha256=digest(s/'reference_field.bin'),short_regression_files=len(legacy),short_snapshot_rows=len(orig))
(root/'calibration.json').write_text(json.dumps(cal,indent=2)+'\n')
print(json.dumps(cal),flush=True)
with ThreadPoolExecutor(max_workers=2) as pool:
 completed=list(pool.map(lambda a:run(*a),[('A','-'),('U',str(u)),('R',str(s/'reference_field.bin'))]))
print('completed',completed,flush=True)
for arm in ['S','A','U','R']:
 d=root/'runs'/arm
 manifest={p.name:digest(p) for p in sorted(d.iterdir()) if p.is_file() and p.name!='manifest.json'}
 (d/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
