import random,collections,itertools,json,argparse,time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
COMP=str.maketrans('ACGT','TGCA')
def simulate(job):
 seed,side,k,gain,mode,steps=job
 rng=random.Random(seed);sr=random.Random(seed+123456)
 cells=[list('ACGT'*(256//(side*side))) for _ in range(side*side)]
 for c in cells:rng.shuffle(c)
 ev=collections.Counter();trace=[];seen=set();previous=set()
 for t in range(1,steps+1):
  site=rng.randrange(len(cells));p=cells[site]
  if side>1 and rng.random()<.15:
   if p:
    x,y=divmod(site,side);dx,dy=rng.choice(((1,0),(-1,0),(0,1),(0,-1)))
    q=cells[((x+dx)%side)*side+(y+dy)%side]
    i=rng.randrange(len(p));q.append(p[i]);p[i]=p[-1];p.pop();ev['move']+=1
  elif len(p)>=3:
   i,j,l=rng.sample(range(len(p)),3);a,b,c=p[i],p[j],p[l]
   split=rng.random()<.35
   if split and len(a)>1:
    cut=rng.randrange(1,len(a));left,right=a[:cut],a[cut:]
   elif not split and len(a)+len(b)<=24:left,right=a,b
   else:left=right=''
   if left:
    junction=left[-((k+1)//2):]+right[:k//2]
    target=junction.translate(COMP)[::-1]
    if mode=='shuffled':
     chars=list(c);sr.shuffle(chars);c=''.join(chars)
    match=len(junction)==k and target in c
    ev['eligible']+=1;ev['match']+=int(match)
    if rng.random()<.035+gain*match:
     if split:p[i]=left;p.append(right)
     else:p[i]=a+b;p[j]=p[-1];p.pop()
     ev['split' if split else 'join']+=1
  if t%(steps//5)==0:
   pool=list(itertools.chain.from_iterable(cells));types=set(pool)
   trace.append(dict(t=t,molecules=len(pool),types=len(types),new=len(types-seen),retained=len(types&previous),max_length=max(map(len,pool)),events=dict(ev)))
   seen|=types;previous=types
 pool=list(itertools.chain.from_iterable(cells));assert collections.Counter(''.join(pool))==collections.Counter('ACGT'*256)
 c=collections.Counter(pool)
 return dict(seed=seed,side=side,k=k,gain=gain,mode=mode,steps=steps,trace=trace,repeated_long=sum(v for s,v in c.items() if len(s)>=k+2 and v>=2),top=c.most_common(10))
def main():
 p=argparse.ArgumentParser();p.add_argument('--workers',type=int,default=12);p.add_argument('--steps',type=int,default=40000);p.add_argument('--output',required=True);a=p.parse_args()
 jobs=[(seed,side,k,g,mode,a.steps) for seed,side,k,g,mode in itertools.product(range(8),(1,4),(2,3,4),(.3,.65),('matched','shuffled'))]
 jobs += [(seed,side,2,0.,'matched',a.steps) for seed,side in itertools.product(range(8),(1,4))]
 start=time.monotonic()
 with ProcessPoolExecutor(max_workers=a.workers) as ex: rows=list(ex.map(simulate,jobs,chunksize=1))
 with Path(a.output).open('x') as f:json.dump(rows,f,separators=(',',':'))
 print('runs',len(rows),'attempts',len(rows)*a.steps,'workers',a.workers,'seconds',round(time.monotonic()-start,2))
 for side,k,g in itertools.product((1,4),(2,3,4),(.3,.65)):
  aa=[r for r in rows if (r['side'],r['k'],r['gain'],r['mode'])==(side,k,g,'matched')]
  bb=[r for r in rows if (r['side'],r['k'],r['gain'],r['mode'])==(side,k,g,'shuffled')]
  def avg(rs,key):return sum(r['trace'][-1][key] for r in rs)/len(rs)
  def rate(rs):
   return sum((r['trace'][-1]['events'].get('join',0)+r['trace'][-1]['events'].get('split',0))/max(1,r['trace'][-1]['events'].get('eligible',0)) for r in rs)/len(rs)
  print(side,k,g,'matched/shuffled rate',round(rate(aa),4),round(rate(bb),4),'types',avg(aa,'types'),avg(bb,'types'),'retained',avg(aa,'retained'),avg(bb,'retained'),'repeated_long',sum(r['repeated_long'] for r in aa),sum(r['repeated_long'] for r in bb))
if __name__=='__main__':main()

