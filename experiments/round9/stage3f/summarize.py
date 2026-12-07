"""Verify all traces, score finite-horizon viability, and audit odometry."""
import csv,sys,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from continuous_life.navigation import *
root=Path(__file__).resolve().parent
rows=[];gates={}
lines=['# IIIf results','','| Lag | Arm | Alive /6 | Mean life | Survivor late net/tick | Worst survivor late net | Motor/tick | Mean absolute odometry error | Dwell error |','|---:|---|---:|---:|---:|---:|---:|---:|---:|']
extra=[]
for lag in (0,40,100,180):
 folder=Path(f'runs/stage3f-l{lag}')
 rr=list(csv.DictReader((folder/'runs.csv').open()))
 assert len(rr)==30 and {(int(r['seed']),r['arm']) for r in rr}=={(s,a) for s in range(4800,4806) for a in ARMS}
 for r in rr:
  s=int(r['seed']);a=r['arm'];p=folder/f'{lag}_{s}_{a}.npz'
  assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
  with np.load(p,allow_pickle=False) as z:
   tr=z['trace'];log=z['nav'];assert list(z['columns'])==COLS
   m=ledger(tr,s,300,lag);d=dict(zip(COLS,tr.T))
   for k,v in m.items():
    if v is None:assert r[k]==''
    else:np.testing.assert_allclose(float(r[k]),v)
   assert np.max(abs(d['u']))<=.65+1e-12
   assert log.shape==((0,5) if a in ('exact','current') else (len(tr),5))
   if len(log):
    assert np.isfinite(log).all()
    np.testing.assert_array_equal(log[:,0],np.arange(len(tr)))
    np.testing.assert_allclose([float(r[k]) for k in ('gain','anchor_time','corrections')],log[-1,[1,3,4]])
    assert (np.diff(log[:,4])>=0).all()
    truth=np.r_[0.,np.cumsum(d['next_v'][:-1])]
    r['odom_mae']=float(np.mean(abs(log[:,2]-truth)))
    _,pos,_,_=env.exogenous(s,N)
    distance=abs((d['x'][:,None]-pos[:len(tr)]+4)%8-4).min(1)
    dwell=(log[:,3]>=0)&(((log[:,0]-log[:,3])%100)<60)
    r['dwell_error']=float(distance[dwell].mean()) if dwell.any() else None
    r['sign_correct']=int(log[-1,1]*(.075 if s%2==0 else -.075)>0)
   else:
    r['odom_mae']=r['dwell_error']=r['sign_correct']=None
  rows.append(r)
 for a in ARMS:
  zz=[r for r in rr if r['arm']==a]
  alive=[r for r in zz if int(r['survived'])]
  net=[float(r['late_net']) for r in alive]
  av=lambda k:float(np.mean([float(r[k]) for r in zz if r[k] not in ('',None)])) if any(r[k] not in ('',None) for r in zz) else None
  f=lambda x:f'{x:.8f}' if x is not None else 'NA'
  motor=np.mean([float(r['motor'])/int(r['steps']) for r in zz])
  gates[lag,a]=len(alive)>=5 and bool(net) and min(net)>=0
  lines.append(f"| {lag} | {a} | {len(alive)}/6 | {av('steps'):.2f} | {f(np.mean(net) if net else None)} | {f(min(net) if net else None)} | {motor:.8f} | {f(av('odom_mae'))} | {f(av('dwell_error'))} |")
  if a not in ('exact','current'):
   extra.append(f"{lag} {a}: mean anchor time {av('anchor_time'):.2f}, sign correct {sum(r['sign_correct'] for r in zz)}/6, mean corrections {av('corrections'):.1f}.")
with (root/'runs.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
ok=gates[0,'learned'] and gates[180,'learned'] and any(gates[l,'learned'] for l in (40,100))
lines+=['',f"{len(rows)} lives; {sum(int(r['steps']) for r in rows):,} physical ticks; all hashes and combined energy ledgers verified.",'','Gate: '+('PASS' if ok else 'FAIL'),'','## Navigation diagnostics','',*extra,'','Odometry error uses evaluator-only unwrapped integrated true velocity. Dwell error is distance to nearest true patch, not privileged feedback. Means include only actual alive ticks; late net for full survivors only. The known geometry and supplied cyclic schedule remain explicit priors. No learning of schedule or layout; no independent confirmation or indefinite survival claim. Raw traces on Tencent Cloud; checksum manifest here.']
(root/'RESULTS.md').write_text('\n'.join(lines)+'\n')
print('\n'.join(lines))
