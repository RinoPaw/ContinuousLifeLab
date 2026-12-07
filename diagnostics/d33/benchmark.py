"""Bounded structural memory and recurrence."""
import sys,time,json
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from diagnostics.d32b import benchmark as b
from diagnostics.d27 import benchmark as d27
from diagnostics.d30 import benchmark as d30
SEEDS=list(range(1300,1312));B=128;BUFFER=1024;WINDOW=512;CAP=4;K=8
POL=['rich','rich_bank','grow','grow_bank'];X=b.X
def data(seed,kind):
 r,n=d27.rngs(seed);schedule=np.array([0,1,2,0,2,1,0,1,2]);dur=r.integers(7,15,len(schedule))*B
 labels=np.repeat(schedule,dur);u=np.clip(.65*r.normal(size=len(labels)),-1,1)
 if kind=='mixed':
  for i in range(0,len(u),B):
   if r.random()<.5:u[i:i+B]=np.repeat(r.choice([-.65,.65],size=8),16)
 f=l=s=0.;z=[]
 for x,c in zip(u,labels):
  f=.65*f+.35*x;l=.93*l+.07*x
  s,_=d30.plant(['modulated_decay','gated_hold','mult_memory'][c],f,l,x,s);z.append(s)
 z=np.array(z);return u,z+n.normal(0,.03,len(z)),z,labels,np.cumsum(dur)
def trial(seed,kind,policy):
 u,y,z,labels,ends=data(seed,kind);rng=np.random.default_rng(seed+5000)
 g=b.rich() if policy.startswith('rich') else (X,)
 bank=[];rows=[];buf_u=u[:B].copy();buf_y=y[:B].copy();w=b.fit(b.matrix(g,buf_u,{}),buf_y);fits=1;checks=0
 for t in range(B,len(u),B):
  end=t+B;prefix=np.r_[buf_u,u[t:end]];m=len(buf_u);cache={}
  prev=b.matrix(g,prefix,cache)[m:]@w
  latent=np.mean((prev-z[t:end])**2);loss=np.mean((prev-y[t:end])**2)
  candidates=[(g,w,'keep',loss)];checks+=1
  if policy.endswith('bank'):
   for ag,aw in bank:
    p=b.matrix(ag,prefix,cache)[m:]@aw
    candidates.append((ag,aw,'recall',np.mean((p-y[t:end])**2)));checks+=1
  if policy.startswith('grow'):
   budget=K-(len(bank) if policy.endswith('bank') else 0)
   gs={g}
   for _ in range(budget):
    q,op=b.edit(g,rng,True)
    if q in gs:continue
    gs.add(q);a=b.matrix(q,prefix,cache);nw=b.fit(a[max(0,m-WINDOW):m],buf_y[-WINDOW:]);fits+=1;checks+=1
    candidates.append((q,nw,op,np.mean((a[m:]@nw-y[t:end])**2)))
  c=min(candidates,key=lambda q:q[3]+b.PEN*len(q[0]))
  if c[3]+b.PEN*len(c[0])>=loss+b.PEN*len(g)-1e-5:c=candidates[0]
  ng,nw,op,_=c
  if policy.endswith('bank') and (t//B)%3==0:
   oldloss=[x[3] for x in candidates if x[2]=='recall']
   if not oldloss or loss<min(oldloss)*.8-1e-5:
    bank.append((g,w.copy()))
    if len(bank)>CAP:bank.pop(0)
  if op=='recall':
   g,w=ng,nw.copy()
  else:
   g=ng;a=b.matrix(g,prefix,cache);w=b.fit(a[max(0,len(prefix)-WINDOW):],np.r_[buf_y,y[t:end]][-WINDOW:]);fits+=1
  buf_u=prefix[-BUFFER:].copy();buf_y=np.r_[buf_y,y[t:end]][-BUFFER:].copy()
  ep=int(np.searchsorted(ends,t,side='right'))
  rows.append(dict(seed=seed,kind=kind,policy=policy,step=end,regime=int(labels[t]),episode=ep,offset=(t-(ends[ep-1] if ep else 0))//B,latent_mse=latent,noisy_mse=loss,nodes=len(g),archive=len(bank),stored_nodes=sum(len(q) for q,_ in bank),recall=int(op=='recall'),operation=op,fits=fits,checks=checks))
 return rows
def main():
 kind=sys.argv[1];out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False);rows=[]
 for seed in SEEDS:
  for p in POL:
   rr=trial(seed,kind,p);rows+=rr
   print(kind,seed,p,len(rr),round(np.mean([x['latent_mse'] for x in rr]),6),sum(x['recall'] for x in rr),flush=True)
  d27.save(out,'blocks',rows)
 print('DONE',kind,len(rows),flush=True)
if __name__=='__main__':main()
