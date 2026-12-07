import csv,sys,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from continuous_life.effort import *
ref.N=N
root=Path(__file__).resolve().parent
rows=[];lines=['# Post-hoc extended reference audit','','| Lag | Arm | Alive 2000 | Alive 6000 | Mean life | Late net/tick |','|---:|---|---:|---:|---:|---:|']
for lag in (0,40,100,180):
 for arm in ('fixed20','oracle'):
  folder=Path(f'runs/stage3d-{arm}-l{lag}')
  r=list(csv.DictReader((folder/'runs.csv').open()))
  assert len(r)==8 and {int(x['seed']) for x in r}==set(range(4500,4508))
  for x in r:
   s=int(x['seed']);p=folder/f'{lag}_{s}_{arm}.npz'
   assert hashlib.sha256(p.read_bytes()).hexdigest()==x['sha256']
   with np.load(p,allow_pickle=False) as z:
    tr=z['trace'];assert list(z['columns'])==COLS
    m=audit(tr,s,300,lag);d=dict(zip(COLS,tr.T));start=min(2000,len(tr)//2)
    m.update(alive2000=int(len(tr)>=2000 and d['next_E'][1999]>0),late_net=np.mean(d['delivered'][start:]-env.BASAL-d['motor'][start:]))
    for k,v in m.items():np.testing.assert_allclose(v,float(x[k]))
   rows.append(x)
  av=lambda k:np.mean([float(x[k]) for x in r])
  lines.append(f"| {lag} | {arm} | {sum(int(x['alive2000']) for x in r)}/8 | {sum(int(x['survived']) for x in r)}/8 | {av('steps'):.2f} | {av('late_net'):.6f} |")
with (root/'reference.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
lines+=['',f"64 additional lives; {sum(int(x['steps']) for x in rows):,} ticks. All hashes and physical equations audited.",'','These reference runs were added after the factorial results. The privileged reference has true hidden state and future patch trajectories; its failure does not prove infeasibility. No independent confirmation.']
(root/'REFERENCE.md').write_text('\n'.join(lines)+'\n')
print('\n'.join(lines))
