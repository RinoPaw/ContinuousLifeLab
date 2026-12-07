import csv,sys,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from continuous_life.credit import *
root=Path(__file__).resolve().parent
rows=[];lines=['# Stage IIIa results','','| Lag | Arm | Survived /8 | Mean life | Late net/tick | Final lag correct /8 | Mean lag accuracy | Paired life wins vs fixed20 |','|---:|---|---:|---:|---:|---:|---:|---:|']
for lag in (0,40,100,180):
 folder=Path(f'runs/stage3a-l{lag}')
 r=list(csv.DictReader((folder/'runs.csv').open()));assert len(r)==40
 assert len({(x['seed'],x['arm']) for x in r})==40
 for x in r:
  s=int(x['seed']);a=x['arm'];p=folder/f'{lag}_{s}_{a}.npz'
  assert hashlib.sha256(p.read_bytes()).hexdigest()==x['sha256']
  with np.load(p,allow_pickle=False) as z:
   tr=z['trace'];log=z['credit'];assert list(z['columns'])==COLS
   m=audit(tr,s,300,lag)
   d=dict(zip(COLS,tr.T));start=min(500,len(tr)//2)
   m['late_net']=float(np.mean(d['delivered'][start:]-env.BASAL-d['motor'][start:]))
   assert log.shape==(len(tr)//20,5) if a in ('credit','both','known_lag') else log.shape==(0,5)
   if len(log):
    np.testing.assert_array_equal(log[:,0],np.arange(1,len(log)+1)*20)
    assert ((log[:,1:3]>=0)&(log[:,1:3]<=10)).all()
    assert (log[:,3]<=log[:,4]).all()
    m.update(lag_last=log[-1,2]*20,lag_accuracy=np.mean(log[:,2]*20==lag),updates=log[:,3].sum())
   for k,v in m.items():np.testing.assert_allclose(v,float(x[k]))
  rows.append(x)
 base={x['seed']:int(x['steps']) for x in r if x['arm']=='fixed20'}
 for a in ARMS:
  z=[x for x in r if x['arm']==a];assert len(z)==8
  av=lambda k:np.mean([float(x[k]) for x in z])
  correct=sum(int(x['lag_last'])==lag for x in z) if a in ('credit','both','known_lag') else '-'
  acc=f"{av('lag_accuracy'):.3f}" if correct!='-' else '-'
  wins=sum(int(x['steps'])>base[x['seed']] for x in z)
  lines.append(f"| {lag} | {a} | {sum(int(x['survived']) for x in z)}/8 | {av('steps'):.2f} | {av('late_net'):.6f} | {correct} | {acc} | {wins} |")
with (root/'runs.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
lines+=['',f"160 lives; {sum(int(x['steps']) for x in rows):,} actual ticks. All trace hashes and physical audits passed; credit event indices, bounds and counts checked. Late net is measured from min(500, half actual life) to death/censoring, so windows differ by survival. Raw NPZ data on Tencent Cloud runs/stage3a-l{0,40,100,180}; per-run checksum manifest in runs.csv.",'','Gate: FAIL. No positive-lag arm has any survival to horizon. Fixed20 reaches 7/8 at zero lag; all other arms 8/8. The lag estimator uses only a concentration proxy and observed body change. Accuracy includes early estimates and invalid blocks; even known-lag arm reports the separate inferred estimate. No topology or autonomous structure growth evaluated. No claim of causal identification, exact reward redistribution, or indefinite survival.']
(root/'RESULTS.md').write_text('\n'.join(lines)+'\n')
print('\n'.join(lines))
