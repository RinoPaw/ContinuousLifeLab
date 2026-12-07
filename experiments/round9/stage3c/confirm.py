import sys,csv,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from continuous_life.motor import *
def main():
 lag=int(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False)
 rows=[]
 for s in range(4100,4120):
  for a in ARMS[:-1]:
   tr,log=run_motor(s,300,lag,a);m=audit(tr,s,300,lag)
   d=dict(zip(COLS,tr.T));start=min(500,len(tr)//2)
   early=min(200,len(tr))
   path=out/f'{lag}_{s}_{a}.npz';np.savez_compressed(path,trace=tr,columns=COLS,motor=log)
   rows.append(dict(lag=lag,seed=s,arm=a,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),late_net=float(np.mean(d['delivered'][start:]-env.BASAL-d['motor'][start:])),early_intake=float(np.mean(d['intake'][:early])),early_motor=float(np.mean(d['motor'][:early])),gain=float(log[-1,1]) if len(log) else 0.,sign_correct=int(log[-1,1]*(.075 if s%2==0 else -.075)>0) if len(log) else -1,servo_ticks=int(log[:,3].sum()) if len(log) else 0,**m))
  with (out/'runs.csv').open('w') as f:
   w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
  print(lag,s,[(r['arm'],r['steps'],r['servo_ticks']) for r in rows[-4:]],flush=True)
 print('DONE',len(rows),flush=True)
if __name__=='__main__':main()
