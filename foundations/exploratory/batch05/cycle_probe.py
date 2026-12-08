import random,collections,itertools,json,time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from ski import size,reductions
A=(('S','I'),'I');O=(A,A);B=(('S','S'),(('I','I'),('I','I')))
def run(job):
 seed,rate,frag,mode=job
 rng=random.Random(seed);pool=list('SKI'*256)
 if mode!='bare':
  for _ in range(4):
   for c in 'SSIIII':pool.remove(c)
   pool.append(O if mode=='cycle' else B)
 rng.shuffle(pool);ev=collections.Counter();trace=[];seen=set()
 for t in range(1,100001):
  i=rng.randrange(len(pool));x=pool[i]
  if not isinstance(x,str) and rng.random()<frag:
   pool[i]=x[0];pool.append(x[1]);ev['split']+=1
  elif rng.random()<rate and len(pool)>1:
   j=rng.randrange(len(pool)-1);j+=j>=i;y=pool[j]
   if size(x)+size(y)<=48:pool[i]=(x,y);pool[j]=pool[-1];pool.pop();ev['join']+=1
  elif not isinstance(x,str):
   candidates=[]
   for z,extra,need in reductions(x):
    if size(z)>48:continue
    if need is None:candidates.append((z,extra,None))
    else:
     j=next((j for j,q in enumerate(pool) if q==need and j!=i),None)
     if j is not None:candidates.append((z,extra,j))
   if candidates:
    z,extra,j=rng.choice(candidates);pool[i]=z
    if j is not None:
     pool[j]=pool[-1];pool.pop();ev['S']+=1
     if x==O:ev['omega_turnover']+=1
    else:ev['IK']+=1
    pool.extend(extra)
  if t%10000==0:
   c=collections.Counter(pool);seen.update(c)
   trace.append(dict(t=t,n=len(pool),types=len(c),seen=len(seen),omega=c[O],A=c[A],long=sum(n for x,n in c.items() if size(x)>=5 and n>=2),max_size=max(map(size,pool)),events=dict(ev)))
 def atoms(x):return [x] if isinstance(x,str) else atoms(x[0])+atoms(x[1])
 assert collections.Counter(a for x in pool for a in atoms(x))==collections.Counter('SKI'*256)
 return dict(seed=seed,rate=rate,frag=frag,mode=mode,trace=trace)
if __name__=='__main__':
 jobs=list(itertools.product(range(6),(.06,.12),(.05,.12),('bare','cycle','shape')))
 t=time.monotonic()
 with ProcessPoolExecutor(max_workers=12) as ex:r=list(ex.map(run,jobs))
 Path('cycle_probe.json').write_text(json.dumps(r,separators=(',',':')))
 print(len(r),'runs',round(time.monotonic()-t,2),'seconds')
 for m in ('bare','cycle','shape'):
  z=[x for x in r if x['mode']==m]
  print(m,'omega turnover',sum(x['trace'][-1]['events'].get('omega_turnover',0) for x in z),'any omega at final',sum(x['trace'][-1]['omega']>0 for x in z),'long repeat',sum(x['trace'][-1]['long'] for x in z),'seen avg',sum(x['trace'][-1]['seen'] for x in z)/len(z))
