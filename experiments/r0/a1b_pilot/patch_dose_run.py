import json,subprocess,os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
p=Path(__file__).resolve().parent
env=os.environ.copy();env['PATH']=r'D:\Environment\msys64\clang64\bin'+';'+env['PATH']
sel=json.loads((p/'selection.json').read_text())
jobs=[(s,-1,0) for s in range(160,168)]+[(r['seed'],r['tile'],d) for r in sel for d in (10,25,50)]
def run(job):
 s,t,d=job;q=p/f'{s}_{t}_{d}';q.mkdir(exist_ok=False)
 with (q/'run.csv').open('w') as o,(q/'run.err').open('w') as e:
  a=subprocess.run([str(p/'patch_dose.exe'),'2',str(s),str(s+1),str(t),str(d)],cwd=q,env=env,stdout=o,stderr=e)
 return [s,t,d,a.returncode]
with ThreadPoolExecutor(max_workers=24) as ex:
 rows=[]
 for r in ex.map(run,jobs):
  rows.append(r);print(r,flush=True)
(p/'job_results.json').write_text(json.dumps(rows))
