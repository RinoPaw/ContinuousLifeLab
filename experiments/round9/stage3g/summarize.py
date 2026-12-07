"""Re-audit physical traces, residence decisions and phase-specific viability."""
import csv,sys,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from continuous_life.foraging import *
root=Path(__file__).resolve().parent
rows=[];choices=[];gates={};details=[]
lines=['# IIIg exploratory results','','| Condition | Arm | Alive /6 | Mean life | Late net/tick | Phase1 net | Phase3 net | Minimum body reserve |','|---|---|---:|---:|---:|---:|---:|---:|']
for c in CONDITIONS:
 rr=[]
 for mode,arms in [('reference',('oracle',)),('local',ARMS)]:
  folder=Path(f'runs/stage3g-{c}-{mode}')
  batch=list(csv.DictReader((folder/'runs.csv').open()))
  assert len(batch)==6*len(arms) and {(int(r['seed']),r['arm']) for r in batch}=={(s,a) for s in range(4900,4906) for a in arms}
  for r in batch:
   s=int(r['seed']);a=r['arm'];p=folder/f'{s}_{a}.npz'
   assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
   with np.load(p,allow_pickle=False) as z:
    tr=z['trace'];h=z['history'];assert list(z['columns'])==COLS
    m=audit_forage(tr,s,c,180);d=dict(zip(COLS,tr.T))
    for k,v in m.items():
     if v is None:assert r[k]==''
     else:np.testing.assert_allclose(float(r[k]),v)
    assert np.max(abs(d['u']))<=.65+1e-12
    assert h.ndim==2 and h.shape[1]==4
    if a=='oracle':assert len(h)==0
    if len(h):
     assert np.isfinite(h).all() and np.isin(h[:,1],DW).all()
     assert (h[:,0]>=20).all() and (h[:,0]<len(tr)).all()
     np.testing.assert_array_equal(np.diff(h[:,0]),4*(h[:-1,1]+40))
     for t,dwell,reward,nt in h:
      t=int(t);dwell=int(dwell);nt=int(nt);end=t+4*(dwell+40)
      if nt:
       assert nt==2*(dwell+40) and end<len(tr)
       sl=slice(t+2*(dwell+40),end)
       proxy=.05*np.maximum(0,d['obs_c'][sl])-env.BASAL-d['motor'][sl]
       np.testing.assert_allclose(reward,proxy.mean())
      choices.append(dict(condition=c,seed=s,arm=a,t=t,dwell=dwell,reward=reward,samples=nt))
   rr.append(r);rows.append(r)
 for a in ('oracle',)+ARMS:
  zz=[r for r in rr if r['arm']==a];alive=[r for r in zz if int(r['survived'])]
  av=lambda k:np.mean([float(r[k]) for r in zz if r[k]!='']) if any(r[k]!='' for r in zz) else float('nan')
  ok=sum(r['late_net']!='' and float(r['late_net'])>=0 for r in zz)
  slow=[sum(r[f'phase{i}_net']!='' and float(r[f'phase{i}_net'])>=0 for r in zz) for i in (1,3)]
  gates[c,a]=(ok,*slow,av('late_net'))
  lines.append(f"| {c} | {a} | {len(alive)}/6 | {av('steps'):.2f} | {av('late_net'):.8f} | {av('phase1_net'):.8f} | {av('phase3_net'):.8f} | {min(float(r['min_energy']) for r in zz):.6f} |")
  if a in ('random','cumulative','discounted'):
   for k in range(4):
    z=[x['dwell'] for x in choices if x['condition']==c and x['arm']==a and k*3000<=x['t']<(k+1)*3000]
    details.append(f"{c} {a} phase{k}: decision counts20/60/120 {[z.count(i) for i in DW]}, mean dwell {np.mean(z) if z else 'NA'}.")
for name,data in [('runs',rows),('choices',choices)]:
 with (root/(name+'.csv')).open('w') as f:
  w=csv.DictWriter(f,fieldnames=data[0],lineterminator='\n');w.writeheader();w.writerows(data)
best={c:max(gates[c,a][3] for a in ('fixed20','fixed60','fixed120')) for c in CONDITIONS}
ok=all(gates[c,'discounted'][0]>=5 and gates[c,'discounted'][3]>=.95*best[c] for c in CONDITIONS) and min(gates['switch','discounted'][1:3])>=5
lines+=['',f"{len(rows)} lives; {sum(int(r['steps']) for r in rows):,} physical ticks. All trace hashes, renewal/body/queue ledgers, and completed decision proxy rates audited.",'','Gate: '+('PASS' if ok else 'FAIL'),'','Best fixed last-half net: '+str(best),'','## Decision diagnostics','',*details,'','Phase1 and phase3 are zero-indexed, final1500 ticks of second/fourth 3000-tick phase; both slow during switch. Late net for full survivors only; phase values missing for deaths before phase end. Decisions counted by start time, not exposure-weighted. Proxy samples exclude first two visits of each four-visit group. No learner sees true tau, queue or phase. Geometry, action repertoire, gain calibration and travel timing supplied; no independent confirmation or indefinite survival claim. Raw NPZ traces on Tencent Cloud; checksum manifest and decisions here.']
(root/'RESULTS.md').write_text('\n'.join(lines)+'\n');print('\n'.join(lines))
