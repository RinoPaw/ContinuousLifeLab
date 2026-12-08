import pathlib,re,hashlib,collections,random,itertools,subprocess,concurrent.futures,json,sys
from functools import lru_cache
ROOT=pathlib.Path('/home/ubuntu/yuan-foundations')
OLD=ROOT/'batch09/alchemy'
BIN=ROOT/'upstream/AlChemy-core/LambdaReactor/ALCHEMY_EVENTS'
def ident(s):return hashlib.sha256(s.encode()).hexdigest()[:24]
def readpop(p):
 d={}
 for l in p.read_text().splitlines():
  m=re.fullmatch(r'(.*) \{\d+ (\d+) \d+\}',l)
  if m:d[m[1]]=int(m[2])
 assert sum(d.values())==256
 return d
@lru_cache(None)
def parent(seed):
 p=OLD/f's{seed}';pop=readpop(p/'world5')
 seen=set();es=[];t=-1;args=[];product=None
 for l in (p/'events.log').open():
  l=l.rstrip('\n')
  if l.startswith('coll '):
   if 2000<=t<2500 and product:es.append((*args,product))
   t=int(l.split()[1]);args=[];product=None
   if t>=2500:break
  elif l.startswith('ADD: '):seen.add(ident(l[5:]))
  elif l.startswith('LAMBDA: '):
   if len(args)<2:args.append(ident(l[8:]))
   else:product=ident(l[8:])
 nodes={c for a,b,c in es if c not in (a,b)}
 f=collections.defaultdict(set);r=collections.defaultdict(set)
 for a,b,c in es:
  if c in (a,b):continue
  for x in (a,b):
   if x in nodes:f[x].add(c);r[c].add(x)
 def reach(x,g):
  s={x};q=[x]
  while q:
   for y in g[q.pop()]-s:s.add(y);q.append(y)
  return s
 gs=[];left=set(nodes)
 while left:
  x=min(left);g=reach(x,f)&reach(x,r);left-=g;gs.append(g)
 g=max(gs,key=lambda g:(len(g),sorted(g)),default=set())
 return pop,seen,g
def run(job):
 sa,sb,seed,mode=job
 A,ha,ga=parent(sa);B,hb,gb=parent(sb)
 rng=random.Random(seed);known=ha|hb
 ap={ident(x) for x in A};bp={ident(x) for x in B}
 aa=ap-bp;bb=bp-ap
 if mode=='mix':
  pop=collections.Counter(rng.sample(list(collections.Counter(A).elements()),128)+rng.sample(list(collections.Counter(B).elements()),128))
 else:pop=collections.Counter(A if mode=='A' else B)
 path=pathlib.Path(f'{sa}_{sb}_{seed}_{mode}');path.mkdir(exist_ok=True)
 (path/'initial').write_text(''.join(f'{s} {{{i} {n} 0}}\n' for i,(s,n) in enumerate(sorted(pop.items()),1)))
 cfg=(OLD/f's{sa}'/'alchemy.inp').read_text()
 for k,v in [('random seed',seed),('file with initial objects','initial'),('number of collisions to perform',1000),('snapshot interval',200)]:
  cfg=re.sub(r'(?m)^([^\n=]*'+re.escape(k)+r'\s*=)[^\n]*$',lambda m:m[1]+'  '+str(v),cfg)
 (path/'alchemy.inp').write_text(cfg)
 with (path/'events.log').open('w') as o,(path/'stderr.log').open('w') as e:
  p=subprocess.run([str(BIN)],cwd=path,stdout=o,stderr=e,timeout=30)
 assert p.returncode==0 and readpop(path/'world0')==dict(pop)
 result=dict(a=sa,b=sb,seed=seed,mode=mode,initial_types=len(pop),historical_types=len(known),shared_types=len(ap&bp))
 t=-1;args=[];product=None;born=set();direct=set();core=set();used=set();second=set();cross_events=0;success=0
 def finish():
  nonlocal cross_events,success
  if t<0 or product is None:return
  assert len(args)==2
  success+=1
  a,b=args
  if product in (a,b):return
  parents={a,b}
  prior=parents&direct
  if prior:
   used.update(prior)
   if product not in known and product not in born:second.add(product)
  cross=(a in aa and b in bb) or (a in bb and b in aa)
  if cross:
   cross_events+=1
   if product not in known and product not in born:
    direct.add(product)
    if (a in ga and b in gb) or (a in gb and b in ga):core.add(product)
  if product not in known:born.add(product)
 for l in (path/'events.log').open():
  l=l.rstrip('\n')
  if l.startswith('coll '):
   finish();t=int(l.split()[1]);args=[];product=None
   if t==1000:break
  elif l.startswith('LAMBDA: '):
   if len(args)<2:args.append(ident(l[8:]))
   else:product=ident(l[8:])
 final={ident(x) for x in readpop(path/'world5')}
 result.update(success=success,novel=len(born),novel_final=len(born&final),cross_events=cross_events,bridge=len(direct),core_bridge=len(core),bridge_used=len(used),bridge_final=len(direct&final),second_generation=len(second),second_final=len(second&final))
 return result
if __name__=='__main__':
 pair=int(sys.argv[1]);a,b=[(111,222),(333,444)][pair]
 jobs=[(a,b,s,m) for s,m in itertools.product((9201,9202,9203),('mix','A','B'))]
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:rows=list(ex.map(run,jobs))
 pathlib.Path(f'mix{pair}.json').write_text(json.dumps(rows,indent=2))
 for r in rows:print(r)
