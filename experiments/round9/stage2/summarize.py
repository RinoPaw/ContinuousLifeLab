"""Re-audit every saved trace and report preregistered integration targets."""
import csv,sys,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from continuous_life.delivery import *
ROOT=Path(__file__).resolve().parent
lines=['# Stage II results','', '| Recovery tau | Delivery lag | Fixed20 alive | Zero alive | Privileged alive | Fixed20 mean life | Privileged mean life | Gate |','|---:|---:|---:|---:|---:|---:|---:|---|']
allrows=[]
for tau in (75,300):
 folder=Path(f'runs/stage2-t{tau}')
 rows=list(csv.DictReader((folder/'runs.csv').open()))
 assert len(rows)==144
 assert len({(r['lag'],r['seed'],r['arm']) for r in rows})==144
 for r in rows:
  lag=int(r['lag']);seed=int(r['seed']);arm=r['arm']
  path=folder/f'{tau}_{lag}_{seed}_{arm}.npz'
  assert hashlib.sha256(path.read_bytes()).hexdigest()==r['sha256']
  with np.load(path,allow_pickle=False) as z:
   assert list(z['columns'])==COLS
   m=audit(z['trace'],seed,tau,lag)
  for k,v in m.items():np.testing.assert_allclose(v,float(r[k]))
 for lag in (0,40,100,180):
  groups=[[r for r in rows if int(r['lag'])==lag and r['arm']==a] for a in ('fixed20','zero','oracle')]
  assert all(len(g)==12 for g in groups)
  counts=[sum(int(r['survived']) for r in g) for g in groups]
  means=[np.mean([int(r['steps']) for r in g]) for g in groups]
  gate='target' if counts[0]<=6 and counts[2]>=9 else 'not selected'
  lines.append(f'| {tau} | {lag} | {counts[0]}/12 | {counts[1]}/12 | {counts[2]}/12 | {means[0]:.2f} | {means[2]:.2f} | {gate} |')
 allrows+=rows
with (ROOT/'runs.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=allrows[0],lineterminator="\n");w.writeheader();w.writerows(allrows)
lines+=['',f"288 lives; {sum(int(r['steps']) for r in allrows):,} actual ticks. All raw trace SHA-256, motion, stock, queue and body-energy equations and termination checks passed.",'','Raw NPZ lives are retained on Tencent Cloud under runs/stage2-t75 and runs/stage2-t300; runs.csv is their checksum manifest. Privileged reference has actual hidden state and future patch trajectory, not a matched deployable competitor. No reset, no compute energy charge, fixed horizon and supplied motor gate/amplitudes. Conditions selected on exploratory seeds only. No new memory or structural mechanism tested.']
(ROOT/'RESULTS.md').write_text('\n'.join(lines)+'\n')
print('\n'.join(lines))
