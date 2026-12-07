import sys,csv,hashlib,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from continuous_life.delivery import *
def main():
 tau=int(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False)
 rows=[]
 for lag in (0,40,100,180):
  for s in range(4000,4012):
   for a in ("fixed20","zero","oracle"):
    tr=run(s,tau,lag,a);m=audit(tr,s,tau,lag)
    path=out/f"{tau}_{lag}_{s}_{a}.npz";np.savez_compressed(path,trace=tr,columns=COLS)
    rows.append(dict(tau=tau,lag=lag,seed=s,arm=a,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),**m))
   with (out/"runs.csv").open("w") as f:
    w=csv.DictWriter(f,fieldnames=rows[0],lineterminator="\n");w.writeheader();w.writerows(rows)
   print(tau,lag,s,[(r["arm"],r["steps"]) for r in rows[-3:]],flush=True)
 print("DONE",len(rows),flush=True)
if __name__=="__main__":main()
