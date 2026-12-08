import random,collections,itertools,json,time,pathlib,sys,math
from concurrent.futures import ProcessPoolExecutor
ROOT=pathlib.Path.home()/'yuan-foundations'/'batch25'
L=12;N=L*L;INPUTS=tuple(range(0,N,L));INPUTSET=set(INPUTS)
def dist(a,b):
 x,y=divmod(a,L);u,v=divmod(b,L)
 return min(abs(x-u),L-abs(x-u))+min(abs(y-v),L-abs(y-v))
NEAR=[[j for j in range(N) if 0<dist(i,j)<=2 and j not in INPUTSET] for i in range(N)]
ALLOWED=[set(j for j in range(N) if 0<dist(i,j)<=3) for i in range(N)]
def initial(seed):
 r=random.Random(seed)
 edges=[[((i//L-1)%L)*L+i%L,(i//L)*L+(i%L-1)%L] for i in range(N)]
 gates=[r.randrange(4) for _ in range(N)]
 bits=[r.randrange(2) for _ in range(N)]
 return edges,gates,bits
def gate(k,a,b):
 if k==0:return a^b
 if k==1:return 1-(a&b)
 if k==2:return a&b
 return a|b
def valid(e):
 assert all(len(set(v))==2 and all(s in ALLOWED[i] for s in v) for i,v in enumerate(e))
 assert collections.Counter(s for v in e for s in v)==collections.Counter({i:2 for i in range(N)})
def update(e,g,x,r,t,env,mode,stats):
 i=r.randrange(N)
 if env!='wash' and i in INPUTSET:
  phase=(t//(8*N))%2
  x[i]=phase^int(env=='B' and (i//L)%2==1)
 else:x[i]=gate(g[i],x[e[i][0]],x[e[i][1]])
 # One local edge exchange proposal after an update. Both source and destination degrees conserved.
 if i in INPUTSET or r.random()>=.35:return
 j=r.choice(NEAR[i]);a=r.randrange(2);b=r.randrange(2)
 u,v=e[i][a],e[j][b]
 if u==v or v not in ALLOWED[i] or u not in ALLOWED[j] or v==e[i][1-a] or u==e[j][1-b]:return
 stats['valid']+=1
 if x[u]==x[v] or x[i]==x[j]:return
 stats['eligible']+=1
 aligned=x[u]==x[i]
 accept=(mode=='match' and not aligned) or (mode=='anti' and aligned) or (mode=='neutral' and r.random()<.5)
 if accept:
  e[i][a],e[j][b]=v,u;stats['swap']+=1
def observe(e,x,t,stats,origin):
 valid(e)
 return dict(t=t,active=sum(x)/N,alignment=sum(x[i]==x[s] for i,v in enumerate(e) for s in v)/(2*N),changed=sum(e[i][j]!=origin[i][j] for i in range(N) for j in range(2)),stats=dict(stats))
def drive(e,g,x,seed,env,steps,mode):
 r=random.Random(seed);stats=collections.Counter();trace=[]
 origin=[v[:] for v in e]
 for t in range(steps):
  update(e,g,x,r,t,env,mode,stats)
  if (t+1)%20000==0:trace.append(observe(e,x,t+1,stats,origin))
 valid(e)
 return trace,dict(stats)
def probe(e,g,seed,env):
 # Frozen graph; identical initial state and update sequence across history branches.
 r=random.Random(seed);x=[r.randrange(2) for _ in range(N)]
 sums=[[0]*N for _ in range(2)];counts=[0,0]
 for t in range(16*16*N):
  i=r.randrange(N);phase=(t//(8*N))%2
  if i in INPUTSET:x[i]=phase^int(env=='B' and (i//L)%2==1)
  else:x[i]=gate(g[i],x[e[i][0]],x[e[i][1]])
  if (t+1)%N==0 and t>=4*16*N:
   counts[phase]+=1
   for j in range(N):sums[phase][j]+=x[j]
 response=[abs(sums[0][i]/counts[0]-sums[1][i]/counts[1]) for i in range(N) if i not in INPUTSET]
 return dict(mean=sum(response)/len(response),strong=sum(v>.25 for v in response),profile=response)
def run(job):
 seed,mode=job
 origin,g,bits=initial(seed)
 states={}
 for env in ('A','B'):
  e=[v[:] for v in origin];x=bits[:]
  trace,stats=drive(e,g,x,seed+10000,env,80000,mode)
  exposure=[v[:] for v in e]
  early=[probe(exposure,g,seed+30000,p)['mean'] for p in ('A','B')]
  wash,wstats=drive(e,g,x,seed+20000,'wash',40000,mode)
  late=[probe(e,g,seed+30000,p) for p in ('A','B')]
  states[env]=dict(edges=e,bits=x,trace=trace,wash=wash,stats=stats,wstats=wstats,early=early,late=late)
 a,b=states['A'],states['B']
 score=lambda a,b:min(a[0]-b[0],b[1]-a[1])
 av=[v['mean'] for v in a['late']];bv=[v['mean'] for v in b['late']]
 result=dict(seed=seed,mode=mode,early_score=score(a['early'],b['early']),late_score=score(av,bv),early=[a['early'],b['early']],late=[av,bv],edge_difference=sum(u!=v for x,y in zip(a['edges'],b['edges']) for u,v in zip(x,y)),profile_difference=[sum(abs(x-y) for x,y in zip(a['late'][i]['profile'],b['late'][i]['profile']))/(N-len(INPUTS)) for i in (0,1)],swaps=[z['stats'].get('swap',0)+z['wstats'].get('swap',0) for z in (a,b)])
 p=ROOT/f'{seed}_{mode}';p.mkdir(parents=True,exist_ok=True)
 (p/'state.json').write_text(json.dumps(dict(seed=seed,mode=mode,gates=g,initial_edges=origin,states=states),separators=(',',':')))
 return result
if __name__=='__main__':
 ROOT.mkdir(exist_ok=True)
 seeds=list(map(int,sys.argv[1:]));jobs=list(itertools.product(seeds,('fixed','match','anti','neutral')))
 t=time.monotonic()
 with ProcessPoolExecutor(max_workers=12) as ex:rows=list(ex.map(run,jobs,chunksize=1))
 (ROOT/f'results{seeds[0]}.json').write_text(json.dumps(rows,separators=(',',':')))
 print('pairs',len(rows),'seconds',time.monotonic()-t)
 for m in ('fixed','match','anti','neutral'):
  z=[r for r in rows if r['mode']==m]
  print(m,'early scores',[round(r['early_score'],4) for r in z],'late',[round(r['late_score'],4) for r in z],'profile difference',sum(sum(r['profile_difference'])/2 for r in z)/len(z),'edge difference',sum(r['edge_difference'] for r in z)/len(z),'swaps',sum(sum(r['swaps']) for r in z))

