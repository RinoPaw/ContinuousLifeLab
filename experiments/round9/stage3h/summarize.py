"""Audit traces and independently reconstruct decisions from causal feedback."""
import csv,sys,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from continuous_life.context_forage import *
root=Path(__file__).resolve().parent
rows=[];choices=[]
for mode,arms in (("controls",ARMS[:3]),("learned",ARMS[3:])):
 folder=Path('runs/stage3h-'+mode)
 batch=list(csv.DictReader((folder/'runs.csv').open()))
 assert len(batch)==18 and {(int(r['seed']),r['arm']) for r in batch}=={(s,a) for s in range(5002,5008) for a in arms}
 for r in batch:
  seed=int(r['seed']);arm=r['arm'];p=folder/f'{seed}_{arm}.npz'
  assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
  with np.load(p,allow_pickle=False) as z:
   tr=z['trace'];h=z['history'];assert list(z['columns'])==COLS
   for k,v in audit_context(tr,seed).items():
    if v is None:assert r[k]==''
    else:np.testing.assert_allclose(float(r[k]),v)
   d=dict(zip(COLS,tr.T));assert h.shape[1]==7
   cue=0;pre=[];post=[]
   for u,c in zip(d['u'],d['motor']):
    pre.append(cue)
    if abs(u)>.01:cue=int(c/(u*u)>.02)
    post.append(cue)
   n=np.zeros((2,2));total=np.zeros((2,2));key=0
   for j,(t,cue,idx,prior,rate,nt,valid) in enumerate(h):
    t,cue,idx,nt,valid=map(int,(t,cue,idx,nt,valid))
    assert pre[t]==cue and 0<=idx<2
    if arm=='reset' and cue!=key:n[:]=0;total[:]=0
    key=cue;slot=cue if arm=='bank' else 0
    if arm=='fixedA':expected=0
    elif arm=='fixedB':expected=1
    elif arm=='mapping':expected=context(t)
    else:
     unseen=np.flatnonzero(n[slot]==0)
     expected=int(unseen[0]) if len(unseen) else int(np.argmax(total[slot]/n[slot]+.0001/np.sqrt(n[slot])))
    assert idx==expected and prior==n[slot,idx]
    end=t+2*sum(OPTIONS[idx])
    if j+1<len(h):
     assert h[j+1,0]==end and nt==end-t
     assert valid==int(all(k==cue for k in post[t:end]))
     np.testing.assert_allclose(rate,np.mean(.05*np.maximum(0,d['obs_c'][t:end])-env.BASAL-d['motor'][t:end]))
     if valid:n[slot,idx]+=1;total[slot,idx]+=rate
    else:assert nt==0
    choices.append(dict(seed=seed,arm=arm,t=t,cue=cue,idx=idx,prior=prior,rate=rate,nt=nt,valid=valid))
  rows.append(r)
for name,data in (('runs',rows),('choices',choices)):
 with (root/(name+'.csv')).open('w') as f:
  w=csv.DictWriter(f,fieldnames=data[0],lineterminator='\n');w.writeheader();w.writerows(data)
lines=['# IIIh results','','| Arm | Alive | Phase0 (A) | Phase1 (B) | Phase2 (A) | Phase3 (B) | Min reserve |','|---|---:|---:|---:|---:|---:|---:|']
stats={};details=[]
for arm in ARMS:
 z=[r for r in rows if r['arm']==arm]
 means=[np.mean([float(r[f'phase{k}_net']) for r in z if r[f'phase{k}_net']!='']) for k in range(4)]
 good=sum(int(r['survived']) and all(float(r[f'phase{k}_net'])>=0 for k in range(4)) for r in z)
 stats[arm]=(good,means)
 lines.append(f"| {arm} | {sum(int(r['survived']) for r in z)}/6 | "+' | '.join(f'{v:.8f}' for v in means)+f" | {min(float(r['min_energy']) for r in z):.6f} |")
 for k in range(4):
  h=[x for x in choices if x['arm']==arm and 3000*k<=x['t']<3000*(k+1)]
  details.append(f"{arm} phase{k}: choices A/B {[sum(x['idx']==j for x in h) for j in (0,1)]}, cue correct {sum(x['cue']==k%2 for x in h)}/{len(h)}, completed valid {sum(x['valid'] for x in h)}.")
good,net=stats['bank']
ok=good>=5 and all(net[k]>max(stats[a][1][k] for a in ('reset','pooled')) and net[k]>=.9*stats['mapping'][1][k] for k in (2,3))
lines+=['',f"{len(rows)} lives; {sum(int(r['steps']) for r in rows):,} physical ticks. {len(choices)} choices audited against observed cost and completed causal rewards.",'','Gate: '+('PASS' if ok else 'FAIL'),f'Bank all-phase positive survivors: {good}/6.','','## Decision counts','',*details,'','Phase net is final1500 ticks of each 3000-tick phase. Conditional means omit deaths before phase end. Choice counts by start time. Motor-cost feedback is an additional observable channel; regime cues thresholded by engineered rule. No latent regime inference or learned schedule geometry. Mapping is privileged only in schedule choice. Raw NPZ on Tencent Cloud. No independent confirmation.']
(root/'RESULTS.md').write_text('\n'.join(lines)+'\n')
print('\n'.join(lines))
