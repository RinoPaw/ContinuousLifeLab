"""Independent ledger and causal decision audit; evaluate frozen gate."""
import csv,sys,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from continuous_life.pressure import *
root=Path(__file__).resolve().parent
rows=[];choices=[]
for tag,pressure in (("zero",0.),("stress",.004)):
 for mode,arms in (("all",ARMS),):
  folder=Path(f'runs/stage3i-confirm-{tag}')
  batch=list(csv.DictReader((folder/'runs.csv').open()))
  assert len(batch)==20*len(arms) and {(int(r['seed']),r['arm']) for r in batch}=={(s,a) for s in range(4600,4620) for a in arms}
  for r in batch:
   seed=int(r['seed']);arm=r['arm'];p=folder/f'{seed}_{arm}.npz'
   assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
   with np.load(p,allow_pickle=False) as z:
    tr=z['trace'];h=z['history'];assert list(z['columns'])==PCOLS
    for k,v in audit_pressure(tr,seed,pressure).items():
     if v is None:assert r[k]==''
     else:np.testing.assert_allclose(float(r[k]),v)
    d=dict(zip(PCOLS,tr.T));starts,regime,_,_=phases(seed,pressure)
    cue=0;pre=[];post=[];lc=np.log(.003)
    for u,bill in zip(d['u'],d['sensed_cost']):
     pre.append(cue)
     if abs(u)>.03:
      lc=.8*lc+.2*(np.log(bill/(u*u))+.405)
      if lc>np.log(.018):cue=1
      elif lc<np.log(.01):cue=0
     post.append(cue)
    np.testing.assert_array_equal(d['cue'],post)
    assert h.ndim==2 and h.shape[1]==7
    n=np.zeros((2,2));total=np.zeros((2,2));key=0;breaks=0
    bank=arm.startswith('bank');interrupt=arm=='mapping' or arm.endswith('_interrupt')
    for j,(t,cue,idx,prior,rate,nt,valid) in enumerate(h):
     t,cue,idx,nt,valid=map(int,(t,cue,idx,nt,valid))
     assert pre[t]==cue
     if arm.startswith('reset') and cue!=key:n[:]=0;total[:]=0
     key=cue;slot=cue if bank else 0
     if arm=='mapping':expected=int(regime[t])
     else:
      unseen=np.flatnonzero(n[slot]==0)
      expected=int(unseen[0]) if len(unseen) else int(np.argmax(total[slot]/n[slot]+.0001/np.sqrt(n[slot])))
     assert idx==expected and prior==n[slot,idx]
     end=int(h[j+1,0]) if j+1<len(h) else len(tr)
     assert (d['choice'][t:end]==idx).all()
     one=sum(OPTIONS[idx]);arrival=t+one
     if j+1<len(h):
      early=interrupt and pre[arrival]!=key and d['obs_E'][arrival]<1.25
      assert end==t+one*(1 if early else 2) and nt==end-t
      breaks+=int(early)
      assert valid==int(all(k==cue for k in post[t:end]))
      np.testing.assert_allclose(rate,np.mean(.05*np.maximum(0,d['obs_c'][t:end])-env.BASAL-d['sensed_cost'][t:end]))
      if valid:n[slot,idx]+=1;total[slot,idx]+=rate
     else:assert nt==0
     choices.append(dict(seed=seed,arm=arm,pressure=pressure,t=t,cue=cue,idx=idx,prior=prior,rate=rate,nt=nt,valid=valid))
    assert breaks==int(r['breaks'])
   rows.append(r)
for name,data in (("runs",rows),("choices",choices)):
 with (root/(name+".csv")).open("w") as f:
  w=csv.DictWriter(f,fieldnames=data[0],lineterminator="\n");w.writeheader();w.writerows(data)
lines=["# IIIi independent confirmation","","| Pressure | Arm | Alive | Mean life | Reserve burden | Wrong exposure | Recurrence min E | Recurrence net | Interruptions |","|---|---|---:|---:|---:|---:|---:|---:|---:|"]
stats={};details=[]
for pressure in (0.,.004):
 for arm in ARMS:
  z=[r for r in rows if float(r["pressure"])==pressure and r["arm"]==arm]
  av=lambda k:float(np.mean([float(r[k]) for r in z if r[k]!=""])) if any(r[k]!="" for r in z) else float("nan")
  alive=sum(int(r["survived"]) for r in z)
  phase=[av(f"phase{k}_net") for k in range(6)]
  stats[pressure,arm]=(alive,av("burden"),av("wrong"),phase)
  lines.append(f"| {pressure} | {arm} | {alive}/20 | {av('steps'):.1f} | {av('burden'):.8f} | {av('wrong'):.6f} | {av('rec_min'):.6f} | {av('rec_net'):.8f} | {sum(int(r['breaks']) for r in z)} |")
  details.append(f"{pressure} {arm}: phase late nets {phase}; recurrence acquisition net {av('rec_acq'):.8f}.")
  if arm.startswith("bank"):
   other=arm.replace("bank","reset")
   comp={r["seed"]:r for r in rows if float(r["pressure"])==pressure and r["arm"]==other}
   details.append(f"{pressure} {arm} vs {other}: paired burden wins {sum(float(r['burden'])<float(comp[r['seed']]['burden']) for r in z)}/20, wrong-exposure wins {sum(float(r['wrong'])<float(comp[r['seed']]['wrong']) for r in z)}/20.")
b=stats[.004,"bank_interrupt"];r=stats[.004,"reset_interrupt"]
feasible=all(stats[p,"mapping"][0]>=16 and all(x>0 for x in stats[p,"mapping"][3]) for p in (0.,.004))
ok=feasible and b[0]>=16 and b[0]>=r[0] and b[1]<r[1] and b[2]<r[2] and all(x>0 for x in b[3])
lines+=["",f"{len(rows)} lives, {sum(int(r['steps']) for r in rows):,} ticks; {len(choices)} decision records. All trace SHA256, physical ledgers, cue histories and decision replay passed.","","Mapping feasibility: "+("PASS" if feasible else "FAIL"),"Gate: "+("PASS" if ok else "FAIL"),"","## Additional metrics","",*details,"","Reserve burden averages max(0,.5-E_next) over first600 ticks of four recurrences, with absorbing zero after death. Wrong option exposure likewise absorbing wrong. Phase means and recurrence net omit incomplete windows; not a survivor-unbiased return comparison. All supplied context thresholds and schedule options remain engineered. Held-out seed confirmation within same world family; no proof of indefinite survival."]
(root/"RESULTS.md").write_text("\n".join(lines)+"\n")
print("\n".join(lines))
