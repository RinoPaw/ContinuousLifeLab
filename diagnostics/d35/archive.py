"""Validate and archive formal results, generate summary."""
import csv,math,json,gzip
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent;results=ROOT/'results'
lines=['# D35 results','', 'Six new paired seeds, 1800 ticks each, stationary and recurring, three arms. 36 trajectories, 64800 ticks.','', '| Condition | Arm | Deaths total | Energy mean | Cooked mean | Zero-death seeds | Recalls | Multi recall parity matches |','|---|---|---:|---:|---:|---:|---:|---:|']
extra=[]
for cond in ('stationary','recurring'):
 folder=results/cond;r=list(csv.DictReader((folder/'runs.csv').open()));t=list(csv.DictReader((folder/'trace.csv').open()))
 assert len(r)==18 and len(t)==32400
 d={(x['seed'],x['arm']):x for x in r};seeds=sorted({x['seed'] for x in r});assert len(seeds)==6 and len(d)==18
 for x in t:
  assert all(math.isfinite(float(v)) for k,v in x.items() if k not in ('condition','arm','event'))
 for arm in ('reset','bank','multi'):
  rr=[d[s,arm] for s in seeds]
  death=sum(int(x['deaths']) for x in rr);energy=np.mean([float(x['mean_energy']) for x in rr]);cooked=np.mean([float(x['cooked']) for x in rr])
  recalls=sum(int(x['recalls']) for x in rr);correct=sum(int(x['correct_multi_recalls']) for x in rr)
  lines.append(f"| {cond} | {arm} | {death} | {energy:.4f} | {cooked:.4f} | {sum(int(x['deaths'])==0 for x in rr)} | {recalls} | {correct if arm=='multi' else 'NA'} |")
  windows=[]
  for s in seeds:
   tr=[x for x in t if x['seed']==s and x['arm']==arm];v=d[s,arm]
   assert len(tr)==1800 and sum(int(x['dead']) for x in tr)==int(v['deaths'])
   assert sum(x['event']=='cooked' for x in tr)==int(v['cooked'])
   assert abs(np.mean([float(x['energy']) for x in tr])-float(v['mean_energy']))<1e-8
   sw=json.loads(v['switches']);win=[x for b in sw[1:] for x in tr[b:b+100]]
   if win:windows.append([np.mean([float(x['energy']) for x in win]),sum(int(x['dead']) for x in win),sum(x['event']=='cooked' for x in win)])
  if windows:extra.append(f"{cond} {arm}: first 100 ticks of each recurring phase after first switch, mean seed energy/deaths/cooked = {np.mean(windows,axis=0).tolist()}.")
 for arm in ('bank','multi'):
  extra.append(f"{cond} {arm} vs reset strict paired wins (death/energy/cooked): "+str([sum(float(d[s,arm][k])*sign>float(d[s,'reset'][k])*sign for s in seeds) for k,sign in [('deaths',-1),('mean_energy',1),('cooked',1)]]))
 for fn in ('trace','audit'):
  p=folder/(fn+'.csv')
  if not p.exists():continue
  with p.with_suffix('.csv.gz').open('wb') as f:
   with gzip.GzipFile(filename='',mode='wb',fileobj=f,mtime=0) as g:g.write(p.read_bytes())
  assert gzip.open(p.with_suffix('.csv.gz'),'rb').read()==p.read_bytes()
lines.extend(['','## Recurrence and paired results','',*extra,'','Recall correctness is a parity-of-origin proxy, not a guarantee that the archived model is uncontaminated. Candidate evidence is correlated; no calibrated confidence or population-level superiority claim. No new active probes, topology generation, or frozen-benchmark confirmation.'])
(ROOT/'RESULTS.md').write_text('\n'.join(lines)+'\n')
print('\n'.join(lines))
