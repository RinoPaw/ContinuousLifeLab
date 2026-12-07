import random,collections,itertools,json,argparse,time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
# A four-letter string acts at its first two symbols and writes its last two.
# Every string can be a substrate or a catalyst. No role or fitness label.
def run(job):
 seed,side,feed,mode,steps=job
 rng=random.Random(seed);null=random.Random(seed+99991)
 alphabet='ACGT';cells=[[] for _ in range(side*side)]
 # random oligomers, no designed replicators
 for n in range(512):
  cells[n%len(cells)].append(''.join(rng.choices(alphabet,k=4)))
 initial=set(itertools.chain.from_iterable(cells))
 counts=collections.Counter();born=set();used=set();history=[];prev=set();edges=collections.Counter()
 for t in range(1,steps+1):
  site=rng.randrange(len(cells));p=cells[site]
  if p and side>1 and rng.random()<.15:
   x,y=divmod(site,side);dx,dy=rng.choice(((1,0),(-1,0),(0,1),(0,-1)))
   q=cells[((x+dx)%side)*side+(y+dy)%side];i=rng.randrange(len(p));q.append(p.pop(i))
  elif len(p)>1:
   i,j=rng.sample(range(len(p)),2);a,b=p[i],p[j]
   code=a
   if mode=='shuffle':
    tmp=list(a);null.shuffle(tmp);code=''.join(tmp)
   pos=b.find(code[:2])
   if pos>=0 and rng.random()<.8:
    new=b[:pos]+code[2:]+b[pos+2:]
    if new!=b:
     p[j]=new;counts['rewrite']+=1
     if new not in initial:born.add(new)
     if a in born:used.add(a)
     edges[(a,b,new)]+=1
   if rng.random()<feed:
    p[j]=''.join(rng.choices(alphabet,k=4));counts['feed']+=1
  if t%(steps//5)==0:
   pool=list(itertools.chain.from_iterable(cells));c=collections.Counter(pool);typ=set(c)
   history.append(dict(t=t,types=len(typ),new_rules=len(born),active_new_rules=len(used),retained=len(typ&prev),dominance=max(c.values())/512,rewrites=counts['rewrite'],top=c.most_common(5)))
   prev=typ
 return dict(seed=seed,side=side,feed=feed,mode=mode,history=history,events=dict(counts),top_edges=[[*k,v] for k,v in edges.most_common(8)],final=dict(c))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',required=True);p.add_argument('--steps',type=int,default=50000);a=p.parse_args()
 jobs=[(*v,a.steps) for v in itertools.product(range(8),(1,4),(.0,.01,.05),('actual','shuffle'))]
 t=time.monotonic()
 with ProcessPoolExecutor(max_workers=12) as ex: rows=list(ex.map(run,jobs))
 Path(a.output).write_text(json.dumps(rows,separators=(',',':')))
 print(len(rows),'runs',len(rows)*a.steps,'attempts',round(time.monotonic()-t,2),'seconds')
 for side,feed,mode in itertools.product((1,4),(.0,.01,.05),('actual','shuffle')):
  z=[r['history'][-1] for r in rows if (r['side'],r['feed'],r['mode'])==(side,feed,mode)]
  print(side,feed,mode,{k:round(sum(r[k] for r in z)/len(z),3) for k in ('types','new_rules','active_new_rules','dominance','rewrites')})
