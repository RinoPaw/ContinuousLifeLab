import sys,csv,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from continuous_life.effort import *
def main():
 lag=int(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False);rows=[]
 for s in range(4500,4508):
  for a in ARMS:
   tr,log=run_effort(s,300,lag,a);m=audit(tr,s,300,lag)
   d=dict(zip(COLS,tr.T));start=min(2000,len(tr)//2);early=min(200,len(tr))
   path=out/f'{lag}_{s}_{a}.npz';np.savez_compressed(path,trace=tr,columns=COLS,effort=log)
   rows.append(dict(lag=lag,seed=s,arm=a,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),alive2000=int(len(tr)>=2000 and d['next_E'][1999]>0),late_net=float(np.mean(d['delivered'][start:]-env.BASAL-d['motor'][start:])),early_intake=float(np.mean(d['intake'][:early])),early_motor=float(np.mean(d['motor'][:early])),**m))
  with (out/'runs.csv').open('w') as f:
   w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
  print(lag,s,[(r['arm'],r['steps']) for r in rows[-len(ARMS):]],flush=True)
 print('DONE',len(rows),flush=True)
if __name__=='__main__':main()
