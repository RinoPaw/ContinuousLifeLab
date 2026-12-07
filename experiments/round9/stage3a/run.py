import sys,csv,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from continuous_life.credit import *
def main():
 lag=int(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False)
 rows=[]
 for s in range(4200,4208):
  for a in ARMS:
   tr,log=run_credit(s,300,lag,a);m=audit(tr,s,300,lag)
   d=dict(zip(COLS,tr.T));start=min(500,len(tr)//2)
   late=float(np.mean(d['delivered'][start:]-env.BASAL-d['motor'][start:]))
   path=out/f'{lag}_{s}_{a}.npz';np.savez_compressed(path,trace=tr,columns=COLS,credit=log)
   rows.append(dict(lag=lag,seed=s,arm=a,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),late_net=late,lag_last=int(log[-1,2])*20 if len(log) else -1,lag_accuracy=float(np.mean(log[:,2]*20==lag)) if len(log) else -1,updates=int(log[:,3].sum()) if len(log) else -1,**m))
  with (out/'runs.csv').open('w') as f:
   w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
  print(lag,s,[(r['arm'],r['steps'],r['lag_last']) for r in rows[-5:]],flush=True)
 print('DONE',len(rows),flush=True)
if __name__=='__main__':main()
