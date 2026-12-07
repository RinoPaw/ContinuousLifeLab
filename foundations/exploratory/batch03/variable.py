import random,collections,itertools,json,argparse,time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
ABC='ACGT'
def simulate(job):
 seed,side,join,mode,steps=job
 rng=random.Random(seed);sr=random.Random(seed+100000)
 cells=[[] for _ in range(side*side)]
 for n in range(384):cells[n%len(cells)].append(''.join(rng.choices(ABC,k=rng.randrange(4,9))))
 initial=set(itertools.chain.from_iterable(cells));born=set();used=set();counts=collections.Counter();trace=[];prev=set();made=collections.Counter()
 for t in range(1,steps+1):
  site=rng.randrange(len(cells));p=cells[site]
  if not p:continue
  if side>1 and rng.random()<.15:
   x,y=divmod(site,side);dx,dy=rng.choice(((1,0),(-1,0),(0,1),(0,-1)))
   cells[((x+dx)%side)*side+(y+dy)%side].append(p.pop(rng.randrange(len(p))))
  elif len(p)>1:
   i,j=rng.sample(range(len(p)),2);a,b=p[i],p[j]
   code=a
   if mode=='shuffle':
    z=list(a);sr.shuffle(z);code=''.join(z)
   if rng.random()<join:
    if len(a+b)<=32:
     new=a+b;p[i]=new;p[j]=p[-1];p.pop();counts['join']+=1
    else:new=''
   elif rng.random()<join and len(b)>=2 and sum(map(len,cells))<768:
    cut=rng.randrange(1,len(b));p[j]=b[:cut];p.append(b[cut:]);counts['split']+=1;new=''
   elif len(code)>=4:
    k=2+int(code[0]==code[-1]);target=code[:k];payload=code[k:]
    loc=b.find(target)
    new=b[:loc]+payload+b[loc+k:] if loc>=0 else ''
    if new and len(new)<=32 and new!=b:
     p[j]=new;counts['rewrite']+=1
     if a in born:used.add(a)
     made[new]+=1
    else:new=''
   else:new=''
   if new and new not in initial:born.add(new)
  if t%(steps//5)==0 or t==steps:
   pool=list(itertools.chain.from_iterable(cells));c=collections.Counter(pool);typ=set(c)
   trace.append(dict(t=t,n=len(pool),types=len(typ),born=len(born),used=len(used),retained=len(typ&prev),mass=sum(map(len,pool)),maxlen=max(map(len,pool)),top=c.most_common(5),events=dict(counts)))
   prev=typ
 pool=list(itertools.chain.from_iterable(cells));c=collections.Counter(pool)
 return dict(seed=seed,side=side,join=join,mode=mode,trace=trace,final=dict(c),made=made.most_common(10))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',required=True);p.add_argument('--steps',type=int,default=30000);a=p.parse_args()
 jobs=[(*v,a.steps) for v in itertools.product(range(12),(1,4),(.02,.10,.25),('actual','shuffle'))]
 t=time.monotonic()
 with ProcessPoolExecutor(max_workers=12) as ex:rows=list(ex.map(simulate,jobs))
 Path(a.output).write_text(json.dumps(rows,separators=(',',':')))
 print('runs',len(rows),'attempts',len(rows)*a.steps,'seconds',round(time.monotonic()-t,2))
 for side,j,mode in itertools.product((1,4),(.02,.10,.25),('actual','shuffle')):
  z=[r['trace'][-1] for r in rows if (r['side'],r['join'],r['mode'])==(side,j,mode)]
  print(side,j,mode,{k:round(sum(r[k] for r in z)/len(z),2) for k in ('n','types','born','used','retained','mass','maxlen')})
