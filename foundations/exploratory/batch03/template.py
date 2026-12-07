import random,collections,itertools,json,argparse,time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
ABC='ACGT'
def run(job):
 seed,side,mode,decay,steps=job
 rng=random.Random(seed);sr=random.Random(seed+99991)
 cells=[[] for _ in range(side*side)]
 for n in range(1024):cells[n%len(cells)].append(ABC[n%4])
 # shuffle globally to avoid single-letter spatial regions
 pool=list(itertools.chain.from_iterable(cells));rng.shuffle(pool)
 for i in range(len(cells)):cells[i]=pool[i::len(cells)]
 counts=collections.Counter();trace=[];previous=set();prevlong=set();ever=set()
 for t in range(1,steps+1):
  site=rng.randrange(len(cells));p=cells[site]
  if side>1 and p and rng.random()<.15:
   x,y=divmod(site,side);dx,dy=rng.choice(((1,0),(-1,0),(0,1),(0,-1)))
   cells[((x+dx)%side)*side+(y+dy)%side].append(p.pop(rng.randrange(len(p))))
  elif p:
   if rng.random()<decay:
    i=rng.randrange(len(p));a=p[i]
    if len(a)>1:
     cut=rng.randrange(1,len(a));p[i]=a[:cut];p.append(a[cut:]);counts['split']+=1
   elif len(p)>=3:
    i,j,k=rng.sample(range(len(p)),3);a,b,c=p[i],p[j],p[k];s=a+b
    if len(s)<=16:
     if mode=='shuffle':
      z=list(c);sr.shuffle(z);c=''.join(z)
     match=s in c
     if rng.random()<.015+.85*(match and mode!='none'):
      p[i]=s;p[j]=p[-1];p.pop();counts['join']+=1
      counts['templated']+=int(match and mode!='none')
      counts['exact']+=int(s==c and mode!='none')
  if t%(steps//5)==0:
   pool=list(itertools.chain.from_iterable(cells));c=collections.Counter(pool);types=set(c);long={s for s,n in c.items() if len(s)>=4 and n>=2};ever|=long
   trace.append(dict(t=t,n=len(pool),types=len(types),long_repeat=len(long),long_retained=len(long&prevlong),long_ever=len(ever),long_mass=sum(len(s)*c[s] for s in long),top=c.most_common(8),events=dict(counts)))
   previous=types;prevlong=long
 pool=list(itertools.chain.from_iterable(cells));assert collections.Counter(''.join(pool))==collections.Counter(ABC*256)
 return dict(seed=seed,side=side,mode=mode,decay=decay,trace=trace,final=dict(collections.Counter(pool)))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',required=True);p.add_argument('--steps',type=int,default=80000);a=p.parse_args()
 jobs=[(*v,a.steps) for v in itertools.product(range(8),(1,4),('actual','shuffle','none'),(.02,.08))]
 t=time.monotonic()
 with ProcessPoolExecutor(max_workers=12) as ex:rows=list(ex.map(run,jobs))
 Path(a.output).write_text(json.dumps(rows,separators=(',',':')))
 print(len(rows),'runs',len(rows)*a.steps,'attempts',round(time.monotonic()-t,2),'seconds')
 for side,mode,decay in itertools.product((1,4),('actual','shuffle','none'),(.02,.08)):
  z=[r['trace'][-1] for r in rows if (r['side'],r['mode'],r['decay'])==(side,mode,decay)]
  print(side,mode,decay,{k:round(sum(r[k] for r in z)/len(z),2) for k in ('n','types','long_repeat','long_retained','long_mass')},'templates',round(sum(r['events'].get('templated',0) for r in z)/len(z),2))
