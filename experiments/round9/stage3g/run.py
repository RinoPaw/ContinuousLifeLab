import sys,csv,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from continuous_life.foraging import *
condition,mode=sys.argv[1:3];out=Path(sys.argv[3]);out.mkdir(parents=True,exist_ok=False)
rows=[]
for s in range(4900,4906):
 for a in (("oracle",) if mode=="reference" else ARMS):
  tr,h=run_forage(s,condition,180,a);m=audit_forage(tr,s,condition,180)
  p=out/f'{s}_{a}.npz';np.savez_compressed(p,trace=tr,columns=COLS,history=h)
  rows.append(dict(condition=condition,seed=s,arm=a,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),**m))
  with (out/'runs.csv').open('w') as f:
   w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
  print(condition,s,a,m['steps'],m['late_net'],flush=True)
print("DONE",len(rows),flush=True)
