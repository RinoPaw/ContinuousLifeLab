import sys,csv
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from continuous_life.schedule import *
C=list(product((20,60,120,200),(40,60,80),("cosine",)))
def scan(seed,tau,cost):
 _,p,_,_=env.exogenous(seed,6000)
 rng=ref.base.rng(seed,3014);x0=(p[0,0]+rng.choice([2.,6.])+rng.uniform(-.15,.15))%8
 x=np.full(len(C),x0);v=np.zeros_like(x);r=np.ones((len(C),2))
 b=.075 if seed%2==0 else -.075
 d=np.array([c[0] for c in C]);s=np.array([c[1] for c in C]);net=np.zeros_like(x)
 for t in range(6000):
  u=control(x,v,b,target(t+1,p[t+1,0],d,s,True))
  x,v,_,r,i,_,_,_=env.transition(x,v,0,r,u,b,p[t+1],1-np.exp(-1/tau))
  if t>=3000:net+=i-env.BASAL-cost*u*u
 return net/3000
if __name__=="__main__":
 rows=[]
 for tau,cost in ((300,.003),(75,.003),(75,.015),(75,.03),(75,.06),(75,.12)):
  z=np.stack([scan(s,tau,cost) for s in (5000,5001)])
  k=np.argmax(z.min(0));print(tau,cost,C[k],z[:,k],flush=True)
  for c,v in zip(C,z.T):rows.append([tau,cost,*c,*v])
 with Path(__file__).with_name('screen.csv').open('w') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(['tau','cost','dwell','travel','form','s5000','s5001']);w.writerows(rows)
