import sys,csv,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from continuous_life.navigation import *
lag=int(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False)
rows=[]
for s in range(4800,4806):
 for a in ARMS:
  tr,log=run_nav(s,300,lag,a);m=ledger(tr,s,300,lag)
  p=out/f'{lag}_{s}_{a}.npz';np.savez_compressed(p,trace=tr,columns=COLS,nav=log)
  rows.append(dict(lag=lag,seed=s,arm=a,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),gain=float(log[-1,1]) if len(log) else None,anchor_time=int(log[-1,3]) if len(log) else None,corrections=int(log[-1,4]) if len(log) else None,**m))
  with (out/'runs.csv').open('w') as f:
   w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
  print(lag,s,a,m['steps'],m['late_net'],flush=True)
print("DONE",len(rows),flush=True)
