"""Post-hoc long-horizon original fixed20 baseline at extended horizon."""
import sys,csv,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from continuous_life.effort import *
ref.N=N
lag=int(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False)
rows=[]
for s in range(4500,4508):
 tr=run(s,300,lag,"fixed20");m=audit(tr,s,300,lag)
 d=dict(zip(COLS,tr.T));start=min(2000,len(tr)//2)
 p=out/f'{lag}_{s}_fixed20.npz';np.savez_compressed(p,trace=tr,columns=COLS)
 rows.append(dict(lag=lag,seed=s,arm="fixed20",sha256=hashlib.sha256(p.read_bytes()).hexdigest(),alive2000=int(len(tr)>=2000 and d['next_E'][1999]>0),late_net=float(np.mean(d['delivered'][start:]-env.BASAL-d['motor'][start:])),**m))
 print(lag,s,m['steps'],flush=True)
with (out/'runs.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
print("DONE",len(rows),flush=True)
