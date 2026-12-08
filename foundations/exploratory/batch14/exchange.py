import os,re,json,pathlib,sys,random,collections,itertools,subprocess,concurrent.futures
ROOT=pathlib.Path('/home/ubuntu/yuan-foundations')
sys.path.insert(0,str(ROOT/'batch10/alchemy'))
from mix import readpop,ident
BIN=ROOT/'upstream/AlChemy-core/LambdaReactor/ALCHEMY_EXCHANGE'
def run(job):
 seed,mode=job;path=pathlib.Path(f'{seed}_{mode}');path.mkdir(exist_ok=True)
 rng=random.Random(seed);initial=[]
 for z,s in enumerate((111,222,333,444)):
  pool=collections.Counter(rng.sample(list(collections.Counter(readpop(ROOT/f'batch09/alchemy/s{s}/world5')).elements()),64))
  initial.append(dict(pool))
  (path/f'init{z}').write_text(''.join(f'{x} {{{i} {n} 0}}\n' for i,(x,n) in enumerate(sorted(pool.items()),1)))
 cfg=(ROOT/'batch09/alchemy/s111/alchemy.inp').read_text()
 def setv(s,k,v):return re.sub(r'(?m)^([^\n=]*'+re.escape(k)+r'\s*=)[^\n]*$',lambda m:m[1]+'  '+str(v),s)
 for k,v in [('number of systems',4),('random seed',seed),('number of collisions to perform',2000),('snapshot interval',500),('file with initial objects','init0')]:cfg=setv(cfg,k,v)
 block=cfg[cfg.index('file with initial objects ='):]
 cfg+=''.join('\n'+setv(block,'file with initial objects',f'init{i}') for i in range(1,4))
 (path/'alchemy.inp').write_text(cfg)
 with (path/'events.log').open('w') as o,(path/'stderr.log').open('w') as e:
  p=subprocess.run([str(BIN)],cwd=path,env={**os.environ,'YUAN_RECIPROCAL':mode,'YUAN_CONTACT':'0.5'},stdout=o,stderr=e,timeout=35)
 assert p.returncode==0,(job,p.returncode)
 def snap(t):
  pools=[{} for _ in range(4)]
  for l in (path/f'world{t}').read_text().splitlines():
   m=re.fullmatch(r'(.*) \{\d+ (\d+) (\d+)\}',l)
   if m:pools[int(m[3])][m[1]]=int(m[2])
  assert [sum(x.values()) for x in pools]==[64]*4
  return pools
 assert snap(0)==initial
 known=set().union(*initial);trace=[]
 for n in range(5):
  pools=snap(n);trace.append(dict(t=n*500,own=sum(sum(p.get(x,0) for x in old) for p,old in zip(pools,initial)),novel=len(set().union(*pools)-known),types=[len(x) for x in pools]))
 pools=[collections.Counter({ident(x):n for x,n in p.items()}) for p in initial]
 seen={x for p in pools for x in p};origin=set(seen)
 events=[];event=None;destination=None
 novel_cross=set();reused=set();local_reused=set();later=set()
 deliveries=0;cross=0;mutual=0;local=0;t=-1
 for l in (path/'events.log').open():
  l=l.rstrip()
  if l.startswith('EVENT: '):
   t,i,j,f,r,m,d=map(int,l.split()[1:])
   if t>=2000:break
   cross+=int(i!=j);mutual+=int(i!=j and d)
   event=dict(i=i,j=j,products={},adds=[])
   destination=None
  elif t>=0:
   if l.startswith('OP1: '):event['a']=ident(l[5:])
   elif l.startswith('OP2: '):event['b']=ident(l[5:])
   elif l.startswith('P1: '):event['products'][1]=ident(l[4:])
   elif l.startswith('P2: '):event['products'][2]=ident(l[4:])
   elif l.startswith(('INSERT1: ','INSERT2: ')):
    which=int(l[6]);destination=int(l.split()[1])
   elif l.startswith('DEL: '):
    x=ident(l[5:]);assert pools[destination][x]>0
    pools[destination][x]-=1
    if not pools[destination][x]:del pools[destination][x]
   elif l.startswith('ADD: '):
    x=ident(l[5:]);assert x==event['products'][which]
    pools[destination][x]+=1
    # Same-event products cannot count as later reuse.
    event['adds'].append(x)
    if len(event['adds'])== (2 if i!=j else 1):
     used={event['a'],event['b']}&novel_cross
     reused.update(used)
     if i==j:local_reused.update(used)
     for x in event['adds']:
      if x not in seen:
       if used:later.add(x)
       if i!=j:novel_cross.add(x)
      seen.add(x)
     if i!=j:deliveries+=2
     else:local+=1
 assert pools==[collections.Counter({ident(x):n for x,n in p.items()}) for p in snap(4)]
 final={x for p in pools for x in p}
 return dict(seed=seed,mode=mode,trace=trace,cross=cross,mutual=mutual,deliveries=deliveries,local=local,cross_novel=len(novel_cross),cross_reused=len(reused),cross_local_reused=len(local_reused),cross_final=len(novel_cross&final),later_products=len(later))
if __name__=='__main__':
 seed=int(sys.argv[1]);jobs=list(itertools.product([seed],('home','exchange')))
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:rows=list(ex.map(run,jobs))
 pathlib.Path(f'exchange{seed}.json').write_text(json.dumps(rows,indent=2))
 for r in rows:print(r['seed'],r['mode'],r['trace'][-1],{k:v for k,v in r.items() if k not in ('trace','seed','mode')})
