import os,json,pathlib,re,subprocess,itertools,concurrent.futures,sys,collections
from reuse import ROOT,OLD,ident,readpop
BIN=ROOT/'upstream/AlChemy-core/LambdaReactor/ALCHEMY_SPATIAL'
def run(job):
 seed,contact=job
 p=pathlib.Path(f'spatial_{seed}_{contact}');p.mkdir(exist_ok=True)
 a=ROOT/'batch09/alchemy/s111/world5';b=ROOT/'batch09/alchemy/s222/world5'
 # 128 objects sampled from each parental pool; same sample across conditions.
 import random
 rng=random.Random(seed)
 A=collections.Counter(rng.sample(list(collections.Counter(readpop(a)).elements()),128))
 B=collections.Counter(rng.sample(list(collections.Counter(readpop(b)).elements()),128))
 def write(name,pop):
  (p/name).write_text(''.join(f'{s} {{{i} {n} 0}}\n' for i,(s,n) in enumerate(sorted(pop.items()),1)))
 write('init0',A);write('init1',B)
 cfg=(ROOT/'batch09/alchemy/s111/alchemy.inp').read_text()
 def setv(s,k,v):return re.sub(r'(?m)^([^\n=]*'+re.escape(k)+r'\s*=)[^\n]*$',lambda m:m[1]+'  '+str(v),s)
 for k,v in [('number of systems',2),('random seed',seed),('number of collisions to perform',1500),('snapshot interval',500),('file with initial objects','init0')]:cfg=setv(cfg,k,v)
 start=cfg.index('file with initial objects =')
 cfg+='\n'+setv(cfg[start:],'file with initial objects','init1')
 (p/'alchemy.inp').write_text(cfg)
 with (p/'events.log').open('w') as o,(p/'stderr.log').open('w') as e:
  r=subprocess.run([str(BIN)],cwd=p,env={**os.environ,'YUAN_CONTACT':str(contact)},stdout=o,stderr=e,timeout=35)
 assert r.returncode==0,(job,r.returncode)
 def snapshot(i):
  pools=[{},{}]
  for l in (p/f'world{i}').read_text().splitlines():
   m=re.fullmatch(r'(.*) \{\d+ (\d+) (\d+)\}',l)
   if m:pools[int(m[3])][m[1]]=int(m[2])
  assert [sum(x.values()) for x in pools]==[128,128]
  return pools
 assert snapshot(0)==[dict(A),dict(B)]
 aa=set(A)-set(B);bb=set(B)-set(A);known=set(A)|set(B)
 trace=[]
 for i in range(4):
  x,y=snapshot(i)
  trace.append(dict(t=500*i,types=[len(x),len(y)],shared=len(x.keys()&y.keys()),parent_retention=[sum(x.get(s,0) for s in aa),sum(y.get(s,0) for s in bb)],novel=len((x.keys()|y.keys())-known)))
 patches=[];success=0;cross_success=0;cur=None;t=-1
 for l in (p/'events.log').open():
  if l.startswith('PATCH: '):cur=list(map(int,l.split()[1:]));patches.append(cur[0]!=cur[1])
  if l.startswith('coll '):t=int(l.split()[1])
  if t>=1500:break
  if t>=0 and l.startswith('ADD: '):success+=1;cross_success+=int(cur[0]!=cur[1])
 return dict(seed=seed,contact=contact,cross=sum(patches[:1500]),success=success,cross_success=cross_success,trace=trace)
if __name__=='__main__':
 jobs=list(itertools.product((12001,12002),(0.,.1,1.)))
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:rows=list(ex.map(run,jobs))
 pathlib.Path('spatial.json').write_text(json.dumps(rows,indent=2))
 for r in rows:print(r)
