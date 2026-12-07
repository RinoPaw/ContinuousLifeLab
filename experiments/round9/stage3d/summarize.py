import csv,sys,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from continuous_life.effort import *
ref.N=N
root=Path(__file__).resolve().parent
rows=[];gates={};effects=[]
lines=['# Stage IIId exploratory results','','| Lag | Arm | Alive 2000 | Alive 6000 | Mean life | Motor/tick | Early intake/tick | Late net/tick |','|---:|---|---:|---:|---:|---:|---:|---:|']
for lag in (0,40,100,180):
 folder=Path(f'runs/stage3d-l{lag}')
 r=list(csv.DictReader((folder/'runs.csv').open()))
 assert len(r)==56 and {(int(x['seed']),x['arm']) for x in r}=={(s,a) for s in range(4500,4508) for a in ARMS}
 for x in r:
  s=int(x['seed']);a=x['arm'];p=folder/f'{lag}_{s}_{a}.npz'
  assert hashlib.sha256(p.read_bytes()).hexdigest()==x['sha256']
  with np.load(p,allow_pickle=False) as z:
   tr=z['trace'];log=z['effort'];assert list(z['columns'])==COLS
   m=audit(tr,s,300,lag);d=dict(zip(COLS,tr.T))
   start=min(2000,len(tr)//2);early=min(200,len(tr))
   m.update(alive2000=int(len(tr)>=2000 and d['next_E'][1999]>0),late_net=np.mean(d['delivered'][start:]-env.BASAL-d['motor'][start:]),early_intake=np.mean(d['intake'][:early]),early_motor=np.mean(d['motor'][:early]))
   assert log.shape==((0,3) if a=='archived_low' else (len(tr)//20,3))
   if len(log):
    np.testing.assert_array_equal(log[:,0],np.arange(1,len(log)+1)*20)
    assert np.isfinite(log).all() and (abs(log[:,1])<=.65).all()
    np.testing.assert_allclose(log[:,2],d['obs_E'][::20][:len(log)])
   if a=='credit_low':
    with np.load(folder/f'{lag}_{s}_archived_low.npz',allow_pickle=False) as old:
     np.testing.assert_array_equal(tr,old['trace'])
   for k,v in m.items():np.testing.assert_allclose(v,float(x[k]))
  rows.append(x)
 for a in ARMS:
  z=[x for x in r if x['arm']==a];av=lambda k:np.mean([float(x[k]) for x in z])
  s2=sum(int(x['alive2000']) for x in z);s6=sum(int(x['survived']) for x in z)
  gates[lag,a]=(s2,s6,av('steps'))
  motor=np.mean([float(x['motor'])/int(x['steps']) for x in z])
  lines.append(f"| {lag} | {a} | {s2}/8 | {s6}/8 | {av('steps'):.2f} | {motor:.6f} | {av('early_intake'):.6f} | {av('late_net'):.6f} |")
 for a in ('full','low','adaptive'):
  effects.append(f"lag{lag}, {a}: credit minus immediate mean restricted life {gates[lag,'credit_'+a][2]-gates[lag,'immediate_'+a][2]:.2f}")
 effects.append(f"lag{lag}, low-vs-full by credit interaction {gates[lag,'credit_low'][2]-gates[lag,'credit_full'][2]-gates[lag,'immediate_low'][2]+gates[lag,'immediate_full'][2]:.2f}")
 for a in ('immediate_adaptive','credit_adaptive'):
  zz=[]
  for s in range(4500,4508):
   with np.load(folder/f'{lag}_{s}_{a}.npz',allow_pickle=False) as z:zz.extend(z['effort'].tolist())
  zz=np.array(zz)
  for lo,hi in ((-1,.5),(.5,1),(1,1.5),(1.5,3)):
   y=zz[(zz[:,2]>=lo)&(zz[:,2]<hi)]
   effects.append(f"lag{lag} {a} E[{lo},{hi}): count {len(y)}, mean |amplitude| {np.mean(abs(y[:,1])) if len(y) else 'NA'}")
with (root/'runs.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
lines+=['',f"{len(rows)} lives (32 duplicate reference replays), {sum(int(x['steps']) for x in rows):,} actual ticks. All trace hashes and physics audits passed. All credit_low traces equal archived reference.",'','## Factorial effects and adaptive selection (descriptive)', '',*effects,'','## Gate']
for a in ('immediate_adaptive','credit_adaptive'):
 ok=gates[0,a][0]>=6 and gates[180,a][0]>=4 and sum(gates[l,a][0]>=4 for l in (40,100,180))>=2 and any(gates[l,a][1]>=4 for l in (40,100,180)) and gates[180,a][2]>max(gates[180,'credit_full'][2],gates[180,'credit_low'][2])
 lines.append(f"- {a}: {'PASS' if ok else 'FAIL'}")
lines+=['','No independent confirmation in this report. Late windows differ by survival; state-bin selections are pooled policy-dependent observations, not causal effects of reserve. Physical effort choices are supplied, not developed. Raw traces on Tencent Cloud; manifest in runs.csv.']
(root/'RESULTS.md').write_text('\n'.join(lines)+'\n')
print('\n'.join(lines))
