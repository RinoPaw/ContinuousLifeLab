import random,collections,itertools,json,argparse,time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
ABC='ACGT'
def run(job):
 seed,side,k,mode,steps=job
 rng=random.Random(seed);sr=random.Random(seed+98765)
 cells=[[] for _ in range(side*side)]
 for n in range(256):cells[n%len(cells)].append(''.join(rng.choices(ABC,k=8)))
 initial=collections.Counter(itertools.chain.from_iterable(cells));orig=collections.Counter(''.join(initial.elements()))
 born=set();used=set();events=collections.Counter();prev=set();trace=[]
 for t in range(1,steps+1):
  pidx=rng.randrange(len(cells));p=cells[pidx]
  if side>1 and p and rng.random()<.15:
   x,y=divmod(pidx,side);dx,dy=rng.choice(((1,0),(-1,0),(0,1),(0,-1)))
   cells[((x+dx)%side)*side+(y+dy)%side].append(p.pop(rng.randrange(len(p))))
  elif len(p)>=3:
   i,j,h=rng.sample(range(len(p)),3);a,b,c=p[i],p[j],p[h];code=c
   if mode=='shuffle':
    z=list(c);sr.shuffle(z);code=''.join(z)
   if len(code)>=2*k:
    u,v=code[:k],code[-k:]
    m,n=a.find(u),b.find(v)
    if m>=0 and n>=0:
     # exchange suffixes after the recognized motifs
     m+=k;n+=k;aa,bb=a[:m]+b[n:],b[:n]+a[m:]
     if aa!=a and max(len(aa),len(bb))<=32:
      p[i],p[j]=aa,bb;events['exchange']+=1
      if c in born:used.add(c)
      for s in (aa,bb):
       if s not in initial:born.add(s)
   if rng.random()<.02:
    if len(p[j])>=2 and len(p)<512:
     z=p[j];cut=rng.randrange(1,len(z));p[j]=z[:cut];p.append(z[cut:]);events['split']+=1
   elif rng.random()<.02 and len(p[i])+len(p[j])<=32:
    z=p[i]+p[j];p[i]=z;p[j]=p[-1];p.pop();events['join']+=1
  if t%(steps//5)==0:
   pool=list(itertools.chain.from_iterable(cells));cnt=collections.Counter(pool);typ=set(cnt)
   trace.append(dict(t=t,n=len(pool),types=len(typ),born=len(born),used=len(used),retained=len(typ&prev),repeated_long=sum(v for s,v in cnt.items() if len(s)>=6 and v>=2),maxlen=max(map(len,pool)),events=dict(events)))
   prev=typ
 pool=list(itertools.chain.from_iterable(cells));assert collections.Counter(''.join(pool))==orig
 return dict(seed=seed,side=side,k=k,mode=mode,trace=trace,final=dict(collections.Counter(pool)))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',required=True);p.add_argument('--steps',type=int,default=50000);a=p.parse_args()
 jobs=[(*v,a.steps) for v in itertools.product(range(12),(1,4),(1,2,3),('actual','shuffle'))]
 t=time.monotonic()
 with ProcessPoolExecutor(max_workers=12) as ex:rows=list(ex.map(run,jobs))
 Path(a.output).write_text(json.dumps(rows,separators=(',',':')))
 print('runs',len(rows),'attempts',len(rows)*a.steps,'seconds',round(time.monotonic()-t,2))
 for side,k,mode in itertools.product((1,4),(1,2,3),('actual','shuffle')):
  z=[r['trace'][-1] for r in rows if (r['side'],r['k'],r['mode'])==(side,k,mode)]
  print(side,k,mode,{x:round(sum(r[x] for r in z)/len(z),2) for x in ('n','types','born','used','retained','repeated_long')},'exchanges',round(sum(r['events'].get('exchange',0) for r in z)/len(z),2))
