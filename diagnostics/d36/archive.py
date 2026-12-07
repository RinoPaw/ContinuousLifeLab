import csv,json,gzip,math
from pathlib import Path
import numpy as np
from collections import Counter
ROOT=Path(__file__).resolve().parent
ARMS=('original','atomic','compose','compose_no_capital')
lines=['# D36 results','', '48 formal trajectories, 57600 interaction ticks. Six paired seeds at each of two initial food pressures.','', '| Initial food | Arm | Deaths total | Mean energy | Cooked total | Food total | Zero-death seeds | Final material mean | Multi-interaction completions |','|---|---|---:|---:|---:|---:|---:|---:|---:|']
extra=[]
for p in (0,25):
 folder=ROOT/'results'/f'p{p}'
 rs=list(csv.DictReader((folder/'runs.csv').open()));tr=list(csv.DictReader((folder/'trace.csv').open()))
 assert len(rs)==24 and len(tr)==28800
 d={(r['seed'],r['arm']):r for r in rs};seeds=sorted({r['seed'] for r in rs})
 assert len(d)==24 and len(seeds)==6
 for a in ARMS:
  rr=[d[s,a] for s in seeds]
  comp=Counter()
  for r in rr:comp.update({int(k):v for k,v in json.loads(r['completed']).items()})
  val=lambda k:sum(float(r[k]) for r in rr)
  multi=sum(v for k,v in comp.items() if k>=2)
  lines.append(f"| {p}% | {a} | {int(val('deaths'))} | {val('mean_energy')/6:.4f} | {int(val('cooked'))} | {int(val('food'))} | {sum(int(r['deaths'])==0 for r in rr)}/6 | {val('material')/6:.3f} | {multi} |")
  extra.append(f"{p}% {a}: completion lengths {dict(sorted(comp.items()))}; mean library/peak/birth/prune/proposals = "+str([round(val(k)/6,3) for k in ('library','peak','births','pruned','proposals')])+f"; capital vetoes {int(val('capital_veto'))}.")
  for r in rr:
   t=[x for x in tr if x['seed']==r['seed'] and x['arm']==a]
   assert len(t)==1200 and sum(int(x['dead']) for x in t)==int(r['deaths'])
   assert sum(x['event']=='cooked' for x in t)==int(r['cooked'])
   assert sum(x['event']=='food' for x in t)==int(r['food'])
   assert abs(np.mean([float(x['energy']) for x in t])-float(r['mean_energy']))<1e-8
   assert all(int(x['library'])<=64 for x in t)
   assert sum(json.loads(r['completed']).values())==int(r['option_completed'])
 for a,b in [('compose','atomic'),('compose','original'),('compose_no_capital','compose')]:
  wins=[sum(float(d[s,a][k])*sign>float(d[s,b][k])*sign for s in seeds) for k,sign in [('deaths',-1),('mean_energy',1),('cooked',1),('material',1)]]
  extra.append(f"{p}% {a} vs {b} strict paired wins (deaths/energy/cooked/material): {wins}.")
 for r in rs:
  for k,v in r.items():
   if k not in ('arm','selected','completed'):assert math.isfinite(float(v))
 path=folder/'trace.csv'
 with (folder/'trace.csv.gz').open('wb') as f:
  with gzip.GzipFile(filename='',mode='wb',fileobj=f,mtime=0) as g:g.write(path.read_bytes())
 assert gzip.open(folder/'trace.csv.gz','rb').read()==path.read_bytes()
lines+=['','## Diagnostics','',*extra,'','No claim of independent confirmation, generalization or emergence beyond bounded inventory-linked composition. Original planning and lower-level engineered safety remain, except explicit capital ablation. Different search costs. See README and LITERATURE.']
(ROOT/'RESULTS.md').write_text('\n'.join(lines)+'\n')
print('\n'.join(lines))
