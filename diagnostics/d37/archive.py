import csv,json,gzip,math
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
ARMS=('hand','none','immediate','delayed')
lines=['# D37 results','','48 trajectories, 57600 ticks, six new paired seeds per pressure.','','| Food | Arm | Deaths | Mean energy | Cooked | Direct food | Mean final material | Mean protected material ticks | Zero death seeds |','|---|---|---:|---:|---:|---:|---:|---:|---:|']
extra=[]
for p in (0,25):
 folder=ROOT/'results'/f'p{p}';rs=list(csv.DictReader((folder/'runs.csv').open()));tr=list(csv.DictReader((folder/'trace.csv').open()))
 assert len(rs)==24 and len(tr)==28800
 d={(r['seed'],r['arm']):r for r in rs};seeds=sorted({r['seed'] for r in rs});assert len(d)==24 and len(seeds)==6
 for a in ARMS:
  rr=[d[s,a] for s in seeds]
  val=lambda k:sum(float(r[k]) for r in rr)
  lines.append(f"| {p}% | {a} | {int(val('deaths'))} | {val('mean_energy')/6:.4f} | {int(val('cooked'))} | {int(val('food'))} | {val('material')/6:.3f} | {val('protect_material_ticks')/6:.2f} | {sum(int(r['deaths'])==0 for r in rr)}/6 |")
  extra.append(f"{p}% {a}: credits {int(val('credits'))}, capital vetoes {int(val('capital_veto'))}, mean final protected tile count {val('protected')/6:.3f}.")
  for r in rr:
   t=[x for x in tr if x['seed']==r['seed'] and x['arm']==a];assert len(t)==1200
   assert sum(int(x['dead']) for x in t)==int(r['deaths'])
   assert sum(x['event']=='cooked' for x in t)==int(r['cooked'])
   assert sum(x['event']=='food' for x in t)==int(r['food'])
   assert abs(np.mean([float(x['energy']) for x in t])-float(r['mean_energy']))<1e-8
   assert sum(int(x['protect_material']) for x in t)==int(r['protect_material_ticks'])
   for k,v in r.items():
    if k not in ('arm','values'):assert math.isfinite(float(v))
   assert all(math.isfinite(v[1]) and 0<v[0]<=64 for v in json.loads(r['values']).values())
 for a,b in [('delayed','immediate'),('delayed','none'),('delayed','hand')]:
  wins=[sum(float(d[s,a][k])*sign>float(d[s,b][k])*sign for s in seeds) for k,sign in [('deaths',-1),('mean_energy',1),('cooked',1),('material',1)]]
  extra.append(f"{p}% {a} vs {b} strict paired wins (deaths/energy/cooked/material): {wins}.")
 path=folder/'trace.csv'
 with (folder/'trace.csv.gz').open('wb') as f:
  with gzip.GzipFile(filename='',mode='wb',fileobj=f,mtime=0) as g:g.write(path.read_bytes())
 assert gzip.open(folder/'trace.csv.gz','rb').read()==path.read_bytes()
lines+=['','## Diagnostics','',*extra,'','Observed reward is clipped energy change; delayed returns are associational. No causal preservation effect or endogenous goal discovery established.']
(ROOT/'RESULTS.md').write_text('\n'.join(lines)+'\n');print('\n'.join(lines))
