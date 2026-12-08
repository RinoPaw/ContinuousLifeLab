import pathlib,json,subprocess,collections,sys,time,itertools,random,gzip,functools
from concurrent.futures import ProcessPoolExecutor
ROOT=pathlib.Path.home()/'yuan-foundations/batch26'
N=576
def comps(edges):
 adj=[[] for _ in edges]
 for i,v in enumerate(edges):
  for a in v:
   if a>=0:adj[a].append(i);adj[i].append(a)
 seen=set();out=[]
 for i in range(N):
  if i in seen:continue
  c=[i];seen.add(i)
  for j in c:
   for k in adj[j]:
    if k not in seen:seen.add(k);c.append(k)
  out.append(tuple(sorted(c)))
 return out
@functools.lru_cache(maxsize=32)
def patterns(n):
 full=(1<<(1<<n))-1
 return full,[sum(1<<i for i in range(1<<n) if (i>>j)&1) for j in range(n)]
def compile_module(c,e,g):
 if len(c)>10:return
 c=set(c);out={i:[] for i in c};deg={i:0 for i in c};ports=[]
 for i in sorted(c):
  for k,a in enumerate(e[i]):
   if a<0:ports.append((i,k))
   else:out[a].append(i);deg[i]+=1
 if len(ports)>12:return
 order=[i for i in sorted(c) if not deg[i]]
 for i in order:
  for j in out[i]:
   deg[j]-=1
   if not deg[j]:order.append(j)
 if len(order)!=len(c):return
 full,pat=patterns(len(ports));external=dict(zip(ports,pat))
 def evaluate(force=None):
  vals={}
  for i in order:
   if force and i==force[0]:vals[i]=full if force[1] else 0;continue
   a,b=[external[i,k] if j<0 else vals[j] for k,j in enumerate(e[i])]
   vals[i]=(a^b,full^(a&b),a&b,a|b)[g[i]]
  return vals
 vals=evaluate()
 return out,ports,vals,evaluate
def dependencies(v,n):
 full,pat=patterns(n)
 return sum(bool((v^(v>>(1<<j)))&(full^pat[j])) for j in range(n))
def analyze(prev,e,g,groups):
 owners={i:c for c in groups for i in c}
 res=collections.Counter();examples=[]
 for c,terminals,old in prev:
  res['eligible']+=1
  d=owners[c[0]]
  if not set(c)<=set(d):continue
  if any(e[i][k]!=v for i,k,v in old):continue
  res['preserved']+=1
  if len(d)==len(c):continue
  res['embedded']+=1
  m=compile_module(d,e,g)
  if not m:continue
  out,ports,vals,evalfn=m
  for i in terminals:
   if not any(j not in c for j in out[i]):continue
   if vals[i] in (0,patterns(len(ports))[0]):continue
   affected=[j for j in d if j not in c and not out[j]]
   if not affected:continue
   a,b=evalfn((i,0)),evalfn((i,1))
   if any(vals[j]!=a[j] and vals[j]!=b[j] for j in affected):
    res['causal']+=1
    if len(examples)<2:examples.append(dict(old_nodes=c,new_nodes=d,source=i,affected=[j for j in affected if vals[j]!=a[j] and vals[j]!=b[j]],edges=[(j,e[j]) for j in d],gates=[(j,g[j]) for j in d]))
    break
 return res,examples
def snapshots(raw):
 lines=iter(raw.splitlines())
 for line in lines:
  h=line.split();assert h[0]=='T'
  rows=[list(map(int,next(lines).split())) for _ in range(N)]
  assert [v[0] for v in rows]==list(range(N))
  yield list(map(int,h[1:])),[v[1] for v in rows],[v[2] for v in rows],[v[3:] for v in rows]
def run(job):
 seed,mode,regime,steps,interval=job
 ar,cr={'sparse':(.09,.16),'medium':(.20,.12)}[regime]
 raw=subprocess.check_output([str(ROOT/'assembly'),str(seed),str(mode),str(steps),str(interval),str(ar),str(cr)],text=True)
 prev=[];trace=[];acc=collections.Counter();examples=[]
 for head,g,x,e in snapshots(raw):
  t,links,joins,cuts,flips,ja,ca=head
  groups=comps(e);assert sum(map(len,groups))==N
  assert sum(a>=0 for v in e for a in v)==links
  res,ex=analyze(prev,e,g,groups)
  acc.update(res)
  if ex and len(examples)<6:examples.extend([dict(t=t,**v) for v in ex])
  prev=[];capable=0;dag=0
  for c in groups:
   if not 2<=len(c)<=8:continue
   m=compile_module(c,e,g)
   if not m:continue
   dag+=1
   out,ports,vals,_=m
   terminals=[i for i in c if not out[i] and dependencies(vals[i],len(ports))>=3]
   if terminals:
    capable+=1
    prev.append((c,terminals,[(i,k,v) for i in c for k,v in enumerate(e[i]) if v>=0]))
  trace.append(dict(t=t,links=links,joins=joins,cuts=cuts,flips=flips,ja=ja,ca=ca,components=len(groups),largest=max(map(len,groups)),dag=dag,capable=capable,**res))
 dest=ROOT/'screen'/f'{seed}_{mode}_{regime}';dest.mkdir(parents=True,exist_ok=True)
 with gzip.open(dest/'trajectory.txt.gz','wt') as f:f.write(raw)
 (dest/'examples.json').write_text(json.dumps(examples,separators=(',',':')))
 return dict(seed=seed,mode=mode,regime=regime,steps=steps,interval=interval,total=dict(acc),trace=trace,examples=len(examples))
if __name__=='__main__':
 seeds=list(map(int,sys.argv[1:]));jobs=[(s,m,q,200000,2500) for s,m,q in itertools.product(seeds,range(4),('sparse','medium'))]
 t=time.monotonic()
 with ProcessPoolExecutor(max_workers=24) as ex:rows=list(ex.map(run,jobs,chunksize=1))
 (ROOT/f'results{seeds[0]}.json').write_text(json.dumps(rows,separators=(',',':')))
 print('worlds',len(rows),'updates',sum(r['steps'] for r in rows),'seconds',time.monotonic()-t,flush=True)
 for q,m in itertools.product(('sparse','medium'),range(4)):
  z=[r for r in rows if (r['regime'],r['mode'])==(q,m)]
  print(q,m,'links',sum(r['trace'][-1]['links'] for r in z)/len(z),'largest',sum(r['trace'][-1]['largest'] for r in z)/len(z),'counts',dict(sum((collections.Counter(r['total']) for r in z),collections.Counter())),flush=True)
