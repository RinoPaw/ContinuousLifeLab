from graph import *
from replicate import classify,distances
import statistics
def init3(seed):
 e,g,x=initial(seed);r=random.Random(seed+17)
 for i in range(N):e[i].append((i//L)*L+(i%L+1)%L)
 pair=[(k,(k+r.randrange(1,4))%4) for k in g]
 return e,pair,x
def valid3(e):
 for k in range(3):
  assert sorted(v[k] for v in e)==list(range(N))
 assert all(s in ALLOWED[i] for i,v in enumerate(e) for s in v)
def logic(e,g,x,i):return gate(g[i][x[e[i][2]]],x[e[i][0]],x[e[i][1]])
def signal(i,t,env):
 phase=(t//(8*N))%2
 if env=='B':return phase^((i//L)%2)
 if env=='C':return phase^((i//L//2)%2)
 return phase
def drive3(e,g,x,seed,env,steps,mode):
 r=random.Random(seed);s=collections.Counter()
 for t in range(steps):
  i=r.randrange(N)
  if env!='wash' and i in INPUTSET:x[i]=signal(i,t,env)
  else:
   old=x[i];x[i]=logic(e,g,x,i);s['flips']+=old!=x[i]
  if i in INPUTSET or r.random()>=.35:continue
  j=r.choice(NEAR[i]);port=r.randrange(3);coin=r.random()
  if mode=='data':port%=2
  if mode=='control':port=2
  u,v=e[i][port],e[j][port]
  if v not in ALLOWED[i] or u not in ALLOWED[j]:continue
  s['valid']+=1
  accept=(coin<.08 if mode=='blind' else x[u]!=x[v] and x[i]!=x[j] and x[u]!=x[i])
  if accept:e[i][port],e[j][port]=v,u;s['swaps']+=1;s['control_swaps']+=port==2
 valid3(e);return dict(s)
def probe3(e,g,seed,env):
 r=random.Random(seed);x=[r.randrange(2) for _ in range(N)]
 sums=[[0]*N for _ in range(2)];counts=[0,0]
 for t in range(16*16*N):
  i=r.randrange(N);phase=(t//(8*N))%2
  x[i]=signal(i,t,env) if i in INPUTSET else logic(e,g,x,i)
  if (t+1)%N==0 and t>=4*16*N:
   counts[phase]+=1
   for j in range(N):sums[phase][j]+=x[j]
 # signed phase response (more informative than absolute amplitude).
 return [(sums[1][i]-sums[0][i])/counts[0] for i in range(N) if i not in INPUTSET]
def run3(job):
 seed,mode=job;origin,g,bits=init3(seed)
 data=[[],[]];novel=[[],[]];saves=[[],[]];trace=[]
 for h,env in enumerate(('A','B')):
  for k in range(4):
   e=[v[:] for v in origin];x=bits[:];base=seed+90000+k*100000
   a=drive3(e,g,x,base,env,80000,mode)
   w=drive3(e,g,x,base+10000,'wash',40000,mode)
   data[h].append(sum([probe3(e,g,seed+44444,p) for p in ('A','B')],[]))
   novel[h].append(probe3(e,g,seed+44444,'C'))
   saves[h].append(dict(edges=e,bits=x,exposure=a,wash=w))
 for h in range(2):
  for k in range(4):
   a=saves[h][k]['edges'];b=saves[1-h][k]['edges']
   diffs=[]
   for port in range(3):
    z=[v[:] for v in a]
    for i in range(N):z[i][port]=b[i][port]
    valid3(z)
    q=probe3(z,g,seed+44444,'C')
    diffs.append(dict(port=port,changed=sum(a[i][port]!=b[i][port] for i in range(N)),effect=distances(q,novel[h][k])))
   trace.append(dict(history=h,rep=k,cross=distances(novel[h][k],novel[1-h][k]),interventions=diffs))
 dest=ROOT/'control'/f'{seed}_{mode}';dest.mkdir(parents=True,exist_ok=True)
 (dest/'states.json').write_text(json.dumps(dict(seed=seed,mode=mode,gates=g,states=saves,probe_C=novel,interventions=trace),separators=(',',':')))
 return dict(seed=seed,mode=mode,known=classify(data),novel=classify(novel),interventions=trace,swaps=sum(v['exposure'].get('swaps',0)+v['wash'].get('swaps',0) for group in saves for v in group),control_swaps=sum(v['exposure'].get('control_swaps',0)+v['wash'].get('control_swaps',0) for group in saves for v in group))
if __name__=='__main__':
 seeds=list(map(int,sys.argv[1:]));jobs=list(itertools.product(seeds,('data','control','both','blind')))
 t=time.monotonic()
 with ProcessPoolExecutor(max_workers=12) as ex:rows=list(ex.map(run3,jobs,chunksize=1))
 (ROOT/'control'/f'results{seeds[0]}.json').write_text(json.dumps(rows,separators=(',',':')))
 print('configs',len(rows),'worlds',len(rows)*8,'seconds',time.monotonic()-t,flush=True)
 for m in ('data','control','both','blind'):
  z=[v for v in rows if v['mode']==m]
  print(m,'known/new accuracy',*[round(statistics.mean(v[k]['accuracy'] for v in z),4) for k in ('known','novel')],'swaps',sum(v['swaps'] for v in z),'ctrl',sum(v['control_swaps'] for v in z), 'port effect',*[round(statistics.mean(w['interventions'][p]['effect'] for v in z for w in v['interventions']),5) for p in range(3)],flush=True)
