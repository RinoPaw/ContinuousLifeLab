import os,re,json,pathlib,sys,random,collections,itertools,subprocess,concurrent.futures
ROOT=pathlib.Path('/home/ubuntu/yuan-foundations')
sys.path.insert(0,str(ROOT/'batch10/alchemy'))
from mix import readpop,ident
BIN=ROOT/'upstream/AlChemy-core/LambdaReactor/ALCHEMY_MATERIAL'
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
  p=subprocess.run([str(BIN)],cwd=path,env={**os.environ,'YUAN_MATERIAL_MODE':mode},stdout=o,stderr=e,timeout=35)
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
 links=[];events=[];edge=None;success=False;t=-1;args=[]
 for l in (path/'events.log').open():
  if l.startswith('PATCH: '):
   if edge is not None:events.append((*edge,success))
   edge=tuple(map(int,l.split()[1:]));success=False
  elif l.startswith('MATERIAL: '):
   s=l.split();links.append(dict(t=int(s[1]),shared=list(map(int,s[2:]))))
  elif l.startswith('coll '):t=int(l.split()[1])
  elif l.startswith('ADD: ') and t>=0:success=True
 if edge is not None:events.append((*edge,success))
 assert len(events)==2001 and len(links)==21
 for n in range(5):
  p=snap(n);expect=[sum(min(p[i][x],p[j][x]) for x in p[i].keys()&p[j].keys()) for i in range(4) for j in range(i+1,4)]
  assert links[n*5]['shared']==expect,(job,n,links[n*5],expect)
 windows=[]
 for w in range(4):
  cnt=[[0]*4 for _ in range(4)];ok=[[0]*4 for _ in range(4)]
  for a,b,s in events[w*500:(w+1)*500]:cnt[a][b]+=1;ok[a][b]+=int(s)
  windows.append(dict(t=w*500,attempts=cnt,success=ok))
 return dict(seed=seed,mode=mode,trace=trace,links=links,windows=windows)
if __name__=='__main__':
 seed=int(sys.argv[1]);jobs=list(itertools.product([seed],('material','uniform','reverse')))
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:rows=list(ex.map(run,jobs))
 pathlib.Path(f'results{seed}.json').write_text(json.dumps(rows,indent=2))
 for r in rows:print(r['seed'],r['mode'],r['trace'][-1],r['links'][-1])
