import sys,csv,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from continuous_life.reserve import *
def main():
 lag=int(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False)
 rows=[]
 for s in range(4300,4308):
  for a in ARMS:
   tr,log=run_reserve(s,300,lag,a);m=audit(tr,s,300,lag)
   d=dict(zip(COLS,tr.T));start=min(500,len(tr)//2)
   late=float(np.mean(d['delivered'][start:]-env.BASAL-d['motor'][start:]))
   pending_mae=float(np.mean(abs(log[:,3]-d['pending'][log[:,0].astype(int)-1]))) if len(log) else -1.
   path=out/f'{lag}_{s}_{a}.npz';np.savez_compressed(path,trace=tr,columns=COLS,reserve=log)
   rows.append(dict(lag=lag,seed=s,arm=a,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),late_net=late,lag_last=int(log[-1,1])*20 if len(log) else -1,lag_accuracy=float(np.mean(log[:,1]*20==lag)) if len(log) else -1,pending_mae=pending_mae,**m))
  with (out/'runs.csv').open('w') as f:
   w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
  print(lag,s,[(r['arm'],r['steps'],r['lag_last']) for r in rows[-6:]],flush=True)
 print('DONE',len(rows),flush=True)
if __name__=='__main__':main()
