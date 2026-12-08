import sys, pathlib
sys.path.insert(0,str(pathlib.Path('/mnt/c/Users/rino/yuan-foundations/batch20')))
from material_run import *
BASE=ROOT/'batch21'
BIN=ROOT/'upstream/AlChemy/LambdaReactor/ALCHEMY_TURNOVER'
def run_turn(job):
 seed,mode,materials=job;p=BASE/f'copy_{seed}_{mode}';p.mkdir(exist_ok=True)
 rng=random.Random(seed);names=[x for x in materials for _ in range(32)];rng.shuffle(names)
 coords=[l.split(' ',3)[:3] for l in (OLD/'19001_local/world4').read_text().splitlines()]
 (p/'state').write_text(''.join(' '.join(r+[s])+'\n' for r,s in zip(coords,names)))
 c=collections.Counter(names)
 (p/'initial').write_text(''.join(f'{s} {{{i} {n} 0}}\n' for i,(s,n) in enumerate(sorted(c.items()),1)))
 cfg=(OLD/'19001_local/alchemy.inp').read_text()
 for k,v in [('random seed',seed),('number of collisions to perform',6000),('snapshot interval',1000),('acceptance frequency for copy actions',int(mode[-1]))]:
  cfg=re.sub(r'(?m)^([^\n=]*'+re.escape(k)+r'\s*=)[^\n]*$',lambda m:m[1]+'  '+str(v),cfg)
 (p/'alchemy.inp').write_text(cfg)
 env={**os.environ,'TERM':'dumb','YUAN_PARTICLE_MODE':'local','YUAN_FORCE':'material','YUAN_PARTICLE_STATE':'state','YUAN_RESIDUE':'local','YUAN_TURNOVER':mode[:-1]}
 with (p/'events.log').open('w') as o,(p/'stderr.log').open('w') as e:
  proc=subprocess.run([str(BIN)],cwd=p,env=env,stdout=o,stderr=e,timeout=45)
 assert proc.returncode==0,(job,proc.returncode)
 assert (p/'world0').read_bytes()==(p/'state').read_bytes()
 active=load(p/'world0');res=[];original=set(active);new=set();used=set();t=-1;swaps=0;accepted=0;counts=collections.Counter()
 for l in (p/'events.log').open():
  l=l.rstrip('\n')
  if l.startswith(('EVENT: ','MISS: ','SWAP: ')):
   t=int(l.split()[1])
   if t>=6000:break
   if l.startswith('EVENT: '):_,a,b,v,ok,ext=map(int,l.split()[1:]);accepted+=ok
   elif l.startswith('SWAP: '):
    _,v,q=map(int,l.split()[1:]);active[v],res[q]=res[q],active[v];swaps+=1
  elif t>=0 and l.startswith('OP1: '):assert l[5:]==active[a]
  elif t>=0 and l.startswith('OP2: '):
   bx=l[5:];assert bx==(res[b] if ext else active[b])
  elif t>=0 and l.startswith('DEL: '):assert l[5:]==active[v]
  elif t>=0 and l.startswith('ADD: '):
   prod=l[5:];used.update({active[a],bx}&new)
   if prod not in original:new.add(prod)
  elif t>=0 and l.startswith('RES: '):
   _,i,s=l.split(' ',2);i=int(i);assert s==active[v]
   if i==len(res):res.append(s)
   else:res[i]=s
   active[v]=prod
 assert active==load(p/'world6') and res==load(p/'world6.residue'),job
 (p/'products.json').write_text(json.dumps(sorted(new),separators=(',',':')))
 return dict(seed=seed,mode=mode,new=len(new),reused=len(used),accepted=accepted,swaps=swaps,final=len(set(active)),path=p.name)
if __name__=='__main__':
 BASE.mkdir(exist_ok=True)
 materials=standard_material()
 seeds=list(map(int,sys.argv[1:]));jobs=[(s,m,materials) for s,m in itertools.product(seeds,('baseline0','baseline1','operand0','operand1'))]
 t=time.monotonic()
 with concurrent.futures.ThreadPoolExecutor(max_workers=18) as ex:rows=list(ex.map(run_turn,jobs))
 (BASE/f'copy{seeds[0]}.json').write_text(json.dumps(rows,separators=(',',':')))
 print('runs',len(rows),'seconds',time.monotonic()-t)
 for m in sorted(set(x['mode'] for x in rows)):
  z=[x for x in rows if x['mode']==m];print(m,[(x['seed'],x['new'],x['final'],x['swaps']) for x in z])

