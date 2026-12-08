import pathlib,sys,re,os,random,collections,subprocess,concurrent.futures,itertools,json,numpy as np
ROOT=pathlib.Path('/home/ubuntu/yuan-foundations')
sys.path.insert(0,str(ROOT/'batch10/alchemy'))
from mix import readpop,ident
BIN=ROOT/'upstream/AlChemy-core/LambdaReactor/ALCHEMY_PHYSICS'
def snap(path,i):
 rows=[l.split(' ',3) for l in (path/f'world{i}').read_text().splitlines()]
 assert len(rows)==256 and [int(r[0]) for r in rows]==list(range(256))
 pos=np.array([[float(r[1]),float(r[2])] for r in rows]);assert np.all((pos>=0)&(pos<16))
 return pos,[ident(r[3]) for r in rows]
def measure(pos,ids):
 diff=np.abs(pos[:,None]-pos[None,:]);d=np.sum(np.minimum(diff,16-diff)**2,axis=2)
 near=(d<=5.76)&(~np.eye(256,dtype=bool));equal=np.array(ids)[:,None]==np.array(ids)[None,:]
 p=near.sum()/65280;g=(near&equal).sum()/max(1,near.sum());base=(equal&~np.eye(256,dtype=bool)).sum()/65280
 return dict(neighbors=float(near.sum()/256),pair_density=float(p),same_near=float(g),same_global=float(base),enrichment=float(g/max(base,1e-12)),types=len(set(ids)),isolated=int((near.sum(axis=1)==0).sum()))
def run(job):
 seed,mode=job;p=pathlib.Path(f'{seed}_{mode}');p.mkdir(exist_ok=True)
 rng=random.Random(seed);pop=collections.Counter()
 for s in (111,222,333,444):
  pop.update(rng.sample(list(collections.Counter(readpop(ROOT/f'batch09/alchemy/s{s}/world5')).elements()),64))
 (p/'initial').write_text(''.join(f'{s} {{{i} {n} 0}}\n' for i,(s,n) in enumerate(sorted(pop.items()),1)))
 cfg=(ROOT/'batch09/alchemy/s111/alchemy.inp').read_text()
 for k,v in [('random seed',seed),('file with initial objects','initial'),('number of collisions to perform',4000),('snapshot interval',500)]:
  cfg=re.sub(r'(?m)^([^\n=]*'+re.escape(k)+r'\s*=)[^\n]*$',lambda m:m[1]+'  '+str(v),cfg)
 (p/'alchemy.inp').write_text(cfg)
 with (p/'events.log').open('w') as o,(p/'stderr.log').open('w') as e:
  r=subprocess.run([str(BIN)],cwd=p,env={**os.environ,'YUAN_PARTICLE_MODE':'local','YUAN_FORCE':mode},stdout=o,stderr=e,timeout=40)
 assert r.returncode==0,(job,r.returncode)
 pos,ids=snap(p,0);assert collections.Counter(ids)==collections.Counter({ident(s):n for s,n in pop.items()})
 trace=[dict(t=i*500,**measure(*snap(p,i))) for i in range(9)]
 for i,x in enumerate(trace):
  raw=[l.split(' ',3) for l in (p/f'world{i}').read_text().splitlines()]
  xy=np.array([[float(r[1]),float(r[2])] for r in raw])
  q=np.array([(r[3].count(chr(92))-r[3].count('('))/(r[3].count(chr(92))+r[3].count('(')+1) for r in raw])
  d=np.abs(xy[:,None]-xy[None,:]);near=(np.sum(np.minimum(d,16-d)**2,axis=2)<=5.76)&(~np.eye(256,dtype=bool))
  c=q[:,None]*q[None,:]
  x.update(charge_mean=float(q.mean()),charge_std=float(q.std()),near_charge_product=float(c[near].mean()),global_charge_product=float(c[~np.eye(256,dtype=bool)].mean()))
 state=ids[:];seen=set(ids);born=set();reused=set();loc_reuse=0;accepted=miss=0;v=None;t=-1
 for l in (p/'events.log').open():
  l=l.rstrip('\n')
  if l.startswith('EVENT: '):
   t,a,b,v,ok=map(int,l.split()[1:])
   if t>=4000:break
   accepted+=ok
  elif l.startswith('MISS: '):
   t=int(l.split()[1])
   if t>=4000:break
   miss+=1
  elif l.startswith('OP1: '):assert ident(l[5:])==state[a]
  elif l.startswith('OP2: '):assert ident(l[5:])==state[b]
  elif l.startswith('DEL: '):assert ident(l[5:])==state[v]
  elif t>=0 and l.startswith('ADD: '):
   x=ident(l[5:]);used={state[a],state[b]}&born;reused.update(used)
   if x not in seen:born.add(x);seen.add(x)
   state[v]=x
 assert state==snap(p,8)[1]
 return dict(seed=seed,mode=mode,trace=trace,accepted=accepted,miss=miss,novel=len(born),reused=len(reused),retained=len(born&set(state)))
if __name__=='__main__':
 seed=int(sys.argv[1]);jobs=list(itertools.product([seed],('none','generic','material')))
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:rows=list(ex.map(run,jobs))
 pathlib.Path(f'results{seed}.json').write_text(json.dumps(rows,indent=2))
 for r in rows:print(r['seed'],r['mode'],r['trace'][-1],{k:r[k] for k in ('accepted','miss','novel','reused','retained')})
