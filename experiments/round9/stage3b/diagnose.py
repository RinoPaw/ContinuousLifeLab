"""Post-hoc same-seed feasibility reference; not confirmatory."""
import sys,csv,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from continuous_life.delivery import *
def main():
 out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False)
 rows=[]
 for lag in (0,40,100,180):
  for s in range(4300,4308):
   tr=run(s,300,lag,"oracle");m=audit(tr,s,300,lag)
   path=out/f'{lag}_{s}_oracle.npz';np.savez_compressed(path,trace=tr,columns=COLS)
   rows.append(dict(lag=lag,seed=s,arm="oracle",sha256=hashlib.sha256(path.read_bytes()).hexdigest(),**m))
  print(lag,[(r['seed'],r['steps']) for r in rows[-8:]],flush=True)
 with (out/'oracle.csv').open('w') as f:
  w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
 print("DONE",len(rows),flush=True)
if __name__=="__main__":main()
