import random,collections,itertools,json,time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from functools import lru_cache
@lru_cache(maxsize=8192)
def size(x):return 1 if isinstance(x,str) else size(x[0])+size(x[1])
def reductions(x):
 if isinstance(x,str):return
 a,b=x
 if a=='I':yield b,('I',),None
 if isinstance(a,tuple):
  h,y=a
  if h=='K':yield y,('K',b),None
  if isinstance(h,tuple) and h[0]=='S':
   yield ((h[1],b),(y,b)),('S',),b
 for z,extra,need in reductions(a):yield (z,b),extra,need
 for z,extra,need in reductions(b):yield (a,z),extra,need
def run(job):
 seed,rate,srate,frag,steps=job
 rng=random.Random(seed);pool=list('SKI'*256);rng.shuffle(pool)
 prev=set();seen=set(pool);ev=collections.Counter();trace=[]
 for t in range(1,steps+1):
  i=rng.randrange(len(pool));x=pool[i]
  if not isinstance(x,str) and rng.random()<frag:
   pool[i]=x[0];pool.append(x[1]);ev['split']+=1
  elif rng.random()<rate and len(pool)>1:
   j=rng.randrange(len(pool)-1);j+=j>=i
   y=pool[j]
   if size(x)+size(y)<=32:
    pool[i]=(x,y);pool[j]=pool[-1];pool.pop();ev['join']+=1
  elif not isinstance(x,str):
   cand=list(reductions(x))
   if cand:
    z,extra,need=rng.choice(cand)
    if size(z)<=32:
     if need is None:
      pool[i]=z;pool.extend(extra);ev['IK']+=1
     elif rng.random()<srate:
      j=rng.randrange(len(pool)-1) if len(pool)>1 else -1
      if j>=0:
       j+=j>=i
       if pool[j]==need:
        pool[i]=z;pool[j]=pool[-1];pool.pop();pool.extend(extra);ev['S']+=1
  if t%(steps//5)==0:
   c=collections.Counter(pool);long={x for x,n in c.items() if size(x)>=5 and n>=2};seen.update(c)
   trace.append(dict(t=t,n=len(pool),types=len(c),seen=len(seen),repeated=len(long),retained=len(long&prev),max_size=max(map(size,pool)),events=dict(ev),top=[(repr(x),n) for x,n in c.most_common(6)]));prev=long
 def atoms(x):return [x] if isinstance(x,str) else atoms(x[0])+atoms(x[1])
 assert collections.Counter(a for x in pool for a in atoms(x))==collections.Counter('SKI'*256)
 return dict(seed=seed,rate=rate,srate=srate,frag=frag,trace=trace,final=[(repr(x),n) for x,n in collections.Counter(pool).items()])
if __name__=='__main__':
 jobs=[(*v,120000) for v in itertools.product(range(8),(.015,.04,.08),(0.,1.),(.12,.3))]
 t=time.monotonic()
 with ProcessPoolExecutor(max_workers=12) as ex:r=list(ex.map(run,jobs))
 Path('balanced.json').write_text(json.dumps(r,separators=(',',':')))
 print(len(r),'runs',time.monotonic()-t)
 for rate,s,frag in itertools.product((.015,.04,.08),(0.,1.),(.12,.3)):
  z=[x['trace'][-1] for x in r if x['rate']==rate and x['srate']==s and x['frag']==frag]
  print(rate,s,frag,{k:round(sum(x[k] for x in z)/len(z),2) for k in ('n','seen','repeated','retained','max_size')},'S',sum(x['events'].get('S',0) for x in z))

