"""Re-audit all physical traces and evaluate frozen feasibility criterion."""
import csv,sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from continuous_life.schedule import *
root=Path(__file__).resolve().parent
rows=[];gate=True
lines=['# IIIe constructive viability results','','| Recovery | Lag | Arm | Alive | Mean life | Late net/tick (survivors) | Worst survivor late net | Worst survivor late reserve |','|---:|---:|---|---:|---:|---:|---:|---:|']
for tau in (300,75):
 for lag in (0,40,100,180):
  folder=Path(f'runs/stage3e-t{tau}-l{lag}')
  rr=list(csv.DictReader((folder/'runs.csv').open()))
  arms=('cyclic','oracle','zero') if tau==300 else ('cyclic',)
  assert {(int(r['seed']),r['arm']) for r in rr}=={(s,a) for s in range(4702,4710) for a in arms}
  assert len(rr)==len(arms)*8
  for r in rr:
   s=int(r['seed']);a=r['arm'];p=folder/f'{tau}_{lag}_{s}_{a}.npz'
   assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
   with np.load(p,allow_pickle=False) as z:
    assert list(z['columns'])==COLS
    tr=z['trace'];m=ledger(tr,s,tau,lag)
    assert np.max(abs(tr[:,COLS.index('u')]))<=.65+1e-12
    for k,v in m.items():
     if v is None:assert r[k]==''
     else:np.testing.assert_allclose(float(r[k]),v)
   rows.append(r)
  for a in arms:
   rr_a=[r for r in rr if r['arm']==a]
   alive=[r for r in rr_a if int(r['survived'])]
   avg=lambda k:np.mean([float(r[k]) for r in rr_a])
   late=[float(r['late_net']) for r in alive];reserve=[float(r['late_reserve_min']) for r in alive]
   f=lambda x:f'{x:.8f}' if x is not None else 'NA'
   lines.append(f"| {tau} | {lag} | {a} | {len(alive)}/8 | {avg('steps'):.2f} | {f(np.mean(late) if late else None)} | {f(min(late) if late else None)} | {f(min(reserve) if reserve else None)} |")
   if tau==300 and a=='cyclic':gate&=len(alive)==8 and min(late)>=0
with (root/'runs.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
lines+=['',f"{len(rows)} physical lives, {sum(int(r['steps']) for r in rows):,} ticks; all physical/combined renewal ledgers and trace hashes passed.",'','Selection: '+(root/'selection.json').read_text().strip(),'','Gate: '+('PASS' if gate else 'FAIL'),'','Late net is delivered energy less basal and motor before spill, final 6000 only for full survivors. Missing values for early deaths, never imputed. Positive acquisition balance is not bodily growth after clipping. Privileged position, future patch position and motor sign; not learned or same macro repertoire. No global optimality or indefinite guarantee. Raw NPZ traces on Tencent Cloud, CSV checksum manifest here. Reserved seeds untouched.']
(root/'RESULTS.md').write_text('\n'.join(lines)+'\n')
print('\n'.join(lines))
