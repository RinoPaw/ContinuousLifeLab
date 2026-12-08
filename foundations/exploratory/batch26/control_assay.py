from analyze import *
import statistics
@functools.lru_cache(maxsize=16)
def patterns3(n):
 full=(1<<(1<<n))-1
 return full,[full^(full//((1<<(1<<j))+1)) for j in range(n)]
def deps3(v,n):
 full,pat=patterns3(n)
 return sum(bool((v^(v>>(1<<j)))&(full^pat[j])) for j in range(n))
def compile3(c,e,g):
 if len(c)>7:return
 c=set(c);out={i:[] for i in c};deg={i:0 for i in c};ports=[]
 for i in sorted(c):
  for k,a in enumerate(e[i]):
   if a<0:ports.append((i,k))
   else:out[a].append((i,k));deg[i]+=1
 if len(ports)>14:return
 order=[i for i in sorted(c) if not deg[i]]
 for i in order:
  for j,k in out[i]:
   deg[j]-=1
   if not deg[j]:order.append(j)
 if len(order)!=len(c):return
 full,pat=patterns3(len(ports));external=dict(zip(ports,pat))
 def evaluate(force=None):
  vals={}
  for i in order:
   a,b,s=[(full if force[2] else 0) if force and (i,k)==force[:2] else external[i,k] if j<0 else vals[j] for k,j in enumerate(e[i])]
   v=(a^b,full^(a&b),a&b,a|b)
   vals[i]=(v[g[i]%4]&(full^s))|(v[g[i]//4]&s)
  return vals
 return out,ports,evaluate(),evaluate
def observe3(prev,e,g,groups):
 owners={i:c for c in groups for i in c}
 res=collections.Counter();examples=[]
 for c,terminals,old in prev:
  res['eligible']+=1;d=owners[c[0]]
  if not set(c)<=set(d) or any(e[i][k]!=v for i,k,v in old):continue
  res['preserved']+=1
  if len(d)==len(c):continue
  res['embedded']+=1
  m=compile3(d,e,g)
  if not m:continue
  out,ports,vals,ev=m
  affected=[j for j in d if j not in c and not out[j]]
  if not affected:continue
  roles=set()
  for src in terminals:
   if vals[src] in (0,patterns3(len(ports))[0]):continue
   for dst,port in out[src]:
    if dst in c:continue
    a,b=ev((dst,port,0)),ev((dst,port,1))
    end=[j for j in affected if vals[j]!=a[j] and vals[j]!=b[j]]
    if end:
     role='control' if port==2 else 'data';roles.add(role)
     if role=='control' and len(examples)<2:
      examples.append(dict(old=c,new=d,source=src,receiver=dst,port=port,affected=end,edges=[(j,e[j]) for j in d],gates=[(j,g[j]) for j in d]))
  for role in roles:res['causal_'+role]+=1
  res['causal_any']+=bool(roles);res['causal_both']+=len(roles)==2
 return res,examples
def eligible3(groups,e,g):
 prev=[]
 for c in groups:
  if not 2<=len(c)<=6:continue
  m=compile3(c,e,g)
  if not m:continue
  out,ports,vals,_=m
  term=[i for i in c if not out[i] and deps3(vals[i],len(ports))>=4]
  if term:prev.append((c,term,[(i,k,v) for i in c for k,v in enumerate(e[i]) if v>=0]))
 return prev
def run3(job):
 seed,mode,steps=job;interval=5000
 raw=subprocess.check_output([str(ROOT/'control_assembly'),str(seed),str(mode),str(steps),str(interval),'.09','.16'],text=True)
 history=collections.deque(maxlen=11);totals={k:collections.Counter() for k in (1,4,10)};trace=[];examples=[]
 for head,g,x,e in snapshots(raw):
  t,links,joins,cuts,flips,ja,ca=head;groups=comps(e)
  assert sum(a>=0 for v in e for a in v)==links
  for lag in (1,4,10):
   if len(history)<lag:continue
   res,ex=observe3(history[-lag],e,g,groups);totals[lag].update(res)
   if len(examples)<8:examples.extend(dict(t=t,lag=lag,**v) for v in ex)
  prev=eligible3(groups,e,g);history.append(prev)
  trace.append(dict(t=t,links=links,joins=joins,cuts=cuts,ja=ja,ca=ca,largest=max(map(len,groups)),capable=len(prev),components=len(groups)))
 dest=ROOT/'control'/f'{seed}_{mode}';dest.mkdir(parents=True,exist_ok=True)
 with gzip.open(dest/'trajectory.txt.gz','wt') as f:f.write(raw)
 (dest/'examples.json').write_text(json.dumps(examples,separators=(',',':')))
 return dict(seed=seed,mode=mode,steps=steps,interval=interval,total={k:dict(v) for k,v in totals.items()},trace=trace,examples=len(examples))
if __name__=='__main__':
 # Verify bit-pattern generation and control operation on an isolated node.
 for n in range(1,9):assert patterns3(n)==patterns(n)
 e=[[-1,-1,-1] for _ in range(N)];g=[0]*N;g[0]=0+4*2
 out,p,v,ev=compile3([0],e,g);assert deps3(v[0],3)==3
 seeds=list(map(int,sys.argv[1:]));jobs=[(s,m,1000000) for s,m in itertools.product(seeds,range(4))]
 t=time.monotonic()
 with ProcessPoolExecutor(max_workers=24) as ex:rows=list(ex.map(run3,jobs,chunksize=1))
 (ROOT/f'control{seeds[0]}.json').write_text(json.dumps(rows,separators=(',',':')))
 print('worlds',len(rows),'updates',sum(r['steps'] for r in rows),'seconds',time.monotonic()-t,flush=True)
 for m in range(4):
  z=[r for r in rows if r['mode']==m]
  print(m,'links',statistics.mean(r['trace'][-1]['links'] for r in z),'largest',statistics.mean(r['trace'][-1]['largest'] for r in z),'examples',sum(r['examples'] for r in z))
  for k in (1,4,10):
   a=sum((collections.Counter(r['total'][k]) for r in z),collections.Counter());print(k,dict(a),flush=True)
