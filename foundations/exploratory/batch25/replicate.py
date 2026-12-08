from graph import *
import statistics
def drive2(e,g,x,seed,env,steps,mode,rate):
 r=random.Random(seed);s=collections.Counter()
 for t in range(steps):
  i=r.randrange(N)
  if env!='wash' and i in INPUTSET:x[i]=((t//(8*N))%2)^int(env=='B' and (i//L)%2==1)
  else:x[i]=gate(g[i],x[e[i][0]],x[e[i][1]])
  if i in INPUTSET or r.random()>=.35:continue
  j=r.choice(NEAR[i]);a=r.randrange(2);b=r.randrange(2);coin=r.random()
  u,v=e[i][a],e[j][b]
  if u==v or v not in ALLOWED[i] or u not in ALLOWED[j] or v==e[i][1-a] or u==e[j][1-b]:continue
  s['valid']+=1
  eligible=x[u]!=x[v] and x[i]!=x[j]
  s['eligible']+=eligible
  aligned=x[u]==x[i]
  if mode=='blind':accept=coin<rate
  else:accept=eligible and ((mode=='match' and not aligned) or (mode=='anti' and aligned) or (mode=='neutral' and coin<.5))
  if accept:e[i][a],e[j][b]=v,u;s['swap']+=1
 valid(e);return dict(s)
def distances(a,b):return sum(abs(x-y) for x,y in zip(a,b))/len(a)
def classify(z):
 # leave one paired replicate out: no same-noise history in training.
 hits=0;within=[];cross=[]
 for k in range(4):
  train=[[z[h][j] for j in range(4) if j!=k] for h in range(2)]
  centers=[[statistics.mean(col) for col in zip(*v)] for v in train]
  for h in range(2):
   d=[distances(z[h][k],v) for v in centers]
   hits+=1 if d[h]<d[1-h] else .5 if d[h]==d[1-h] else 0
   within.extend(distances(z[h][k],v) for v in train[h])
   cross.extend(distances(z[h][k],v) for v in train[1-h])
 return dict(accuracy=hits/8,within=statistics.mean(within),between=statistics.mean(cross))
def run_rep(job):
 seed,mode=job;origin,g,bits=initial(seed)
 old=json.loads((ROOT/f'{seed}_match/state.json').read_text())['states']
 rate=sum(v['stats'].get('swap',0)+v['wstats'].get('swap',0) for v in old.values())/sum(v['stats']['valid']+v['wstats']['valid'] for v in old.values())
 early=[[],[]];late=[[],[]];graphs=[[],[]];saves=[]
 for h,env in enumerate(('A','B')):
  for k in range(4):
   e=[v[:] for v in origin];x=bits[:];base=seed+60000+k*100000
   s=drive2(e,g,x,base,env,80000,mode,rate)
   early[h].append(sum([probe(e,g,seed+33333,p)['profile'] for p in ('A','B')],[]))
   w=drive2(e,g,x,base+10000,'wash',40000,mode,rate)
   late[h].append(sum([probe(e,g,seed+33333,p)['profile'] for p in ('A','B')],[]))
   graphs[h].append([int(j in e[i]) for i in range(N) for j in sorted(ALLOWED[i])])
   saves.append(dict(env=env,rep=k,edges=e,bits=x,exposure=s,wash=w))
 dest=ROOT/'replicate'/f'{seed}_{mode}';dest.mkdir(parents=True,exist_ok=True)
 (dest/'states.json').write_text(json.dumps(dict(seed=seed,mode=mode,gates=g,states=saves),separators=(',',':')))
 return dict(seed=seed,mode=mode,early=classify(early),late=classify(late),graph=classify(graphs),rate=rate,swaps=sum(v['exposure'].get('swap',0)+v['wash'].get('swap',0) for v in saves))
if __name__=='__main__':
 seeds=list(map(int,sys.argv[1:]));jobs=list(itertools.product(seeds,('match','anti','neutral','blind')))
 t=time.monotonic()
 with ProcessPoolExecutor(max_workers=12) as ex:rows=list(ex.map(run_rep,jobs,chunksize=1))
 (ROOT/'replicate'/f'results{seeds[0]}.json').write_text(json.dumps(rows,separators=(',',':')))
 print('configurations',len(rows),'worlds',len(rows)*8,'seconds',time.monotonic()-t,flush=True)
 for m in ('match','anti','neutral','blind'):
  z=[r for r in rows if r['mode']==m]
  print(m,[(k,round(statistics.mean(r[k]['accuracy'] for r in z),4),round(statistics.mean(r[k]['between']-r[k]['within'] for r in z),6)) for k in ('early','late','graph')],'swaps',sum(r['swaps'] for r in z),flush=True)
