import sys,csv,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from continuous_life.pressure import *
mode=sys.argv[1];pressure=float(sys.argv[2]);out=Path(sys.argv[3]);out.mkdir(parents=True,exist_ok=False)
rows=[]
for s in range(5100,5106):
 for arm in (ARMS[:1] if mode=="reference" else ARMS[1:]):
  tr,h=run_pressure(s,arm,pressure);m=audit_pressure(tr,s,pressure)
  p=out/f'{s}_{arm}.npz';np.savez_compressed(p,trace=tr,columns=PCOLS,history=h)
  breaks=int(sum(row[5]>0 and row[5]==sum(OPTIONS[int(row[2])]) for row in h))
  rows.append(dict(seed=s,arm=arm,pressure=pressure,breaks=breaks,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),**m))
  with (out/'runs.csv').open('w') as f:
   w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
  print(s,arm,m['steps'],m['burden'],m['wrong'],flush=True)
print('DONE',len(rows),flush=True)
