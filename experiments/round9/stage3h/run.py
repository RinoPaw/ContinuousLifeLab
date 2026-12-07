import csv,sys,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from continuous_life.context_forage import *
mode=sys.argv[1];out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False)
rows=[]
for s in range(5002,5008):
 for a in (ARMS[:3] if mode=="controls" else ARMS[3:]):
  tr,h=run_context(s,a);m=audit_context(tr,s)
  p=out/f'{s}_{a}.npz';np.savez_compressed(p,trace=tr,columns=COLS,history=h)
  rows.append(dict(seed=s,arm=a,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),**m))
  with (out/'runs.csv').open('w') as f:
   w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
  print(s,a,m['steps'],[m[f'phase{k}_net'] for k in range(4)],flush=True)
print('DONE',len(rows),flush=True)
