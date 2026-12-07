"""Reaudit every trace and report paired outcomes."""
import csv,sys,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from continuous_life.reserve import *
root=Path(__file__).resolve().parent
rows=[];lines=['# Stage IIIb results','','| Lag | Arm | Alive /8 | Mean life | Late net/tick | Pending MAE | Paired life wins |','|---:|---|---:|---:|---:|---:|---:|']
gates={}
for lag in (0,40,100,180):
 folder=Path(f'runs/stage3b-l{lag}')
 r=list(csv.DictReader((folder/'runs.csv').open()));assert len(r)==48
 assert len({(x['seed'],x['arm']) for x in r})==48
 for x in r:
  s=int(x['seed']);a=x['arm'];p=folder/f'{lag}_{s}_{a}.npz'
  assert hashlib.sha256(p.read_bytes()).hexdigest()==x['sha256']
  with np.load(p,allow_pickle=False) as z:
   tr=z['trace'];log=z['reserve'];assert list(z['columns'])==COLS
   m=audit(tr,s,300,lag)
   d=dict(zip(COLS,tr.T));start=min(500,len(tr)//2)
   m['late_net']=float(np.mean(d['delivered'][start:]-env.BASAL-d['motor'][start:]))
   assert log.shape==((0,5) if a in ('fixed20','credit') else (len(tr)//20,5))
   if len(log):
    np.testing.assert_array_equal(log[:,0],np.arange(1,len(log)+1)*20)
    assert np.isfinite(log).all() and ((log[:,1]>=0)&(log[:,1]<=10)).all()
    assert ((log[:,2]>=0)&(log[:,2]<=2)).all() and (log[:,3]>=0).all()
    m.update(lag_last=log[-1,1]*20,lag_accuracy=np.mean(log[:,1]*20==lag),pending_mae=np.mean(abs(log[:,3]-d['pending'][log[:,0].astype(int)-1])))
   for k,v in m.items():np.testing.assert_allclose(v,float(x[k]))
  rows.append(x)
 base={x['seed']:int(x['steps']) for x in r if x['arm']=='fixed20'}
 for a in ARMS:
  z=[x for x in r if x['arm']==a];assert len(z)==8
  av=lambda k:np.mean([float(x[k]) for x in z])
  alive=sum(int(x['survived']) for x in z);wins=sum(int(x['steps'])>base[x['seed']] for x in z)
  gates[lag,a]=(alive,wins)
  ma=f"{av('pending_mae'):.4f}" if a not in ('fixed20','credit') else '-'
  lines.append(f"| {lag} | {a} | {alive}/8 | {av('steps'):.2f} | {av('late_net'):.6f} | {ma} | {wins} |")
with (root/'runs.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
lines+=['',f"192 lives; {sum(int(x['steps']) for x in rows):,} actual ticks. All physical audits, trace hashes and reserve-log shape/bounds checked. Late windows start at min(500, half actual life); unequal survival exposure.",'','## Promotion gate']
for a in ARMS[1:]:
 ok=gates[0,a][0]>=6 and sum(gates[l,a][0]>=4 and gates[l,a][1]>0 for l in (40,100,180))>=2
 lines.append(f"- {a}: {'PASS' if ok else 'FAIL'}")
lines+=['','Raw traces in runs/stage3b-l{0,40,100,180} on Tencent Cloud; manifest runs.csv. No independent confirmation, no topology growth.']
(root/'RESULTS.md').write_text('\n'.join(lines)+'\n')
print('\n'.join(lines))
