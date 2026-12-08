from material_run import *
def run_small(job):
 seed,mode,materials=job;p=BASE/f'small_{seed}_{mode}';p.mkdir(exist_ok=True)
 rng=random.Random(seed)
 # Equal counts of generic building blocks; shuffle assignment to the same geometric state.
 # Fresh worlds, not continuations of the historical population.
 names=[x for x in materials for _ in range(32)];rng.shuffle(names)
 coords=[l.split(' ',3)[:3] for l in (OLD/'19001_local/world4').read_text().splitlines()]
 (p/'state').write_text(''.join(' '.join(r+[s])+'\n' for r,s in zip(coords,names)))
 c=collections.Counter(names)
 (p/'initial').write_text(''.join(f'{s} {{{i} {n} 0}}\n' for i,(s,n) in enumerate(sorted(c.items()),1)))
 cfg=(OLD/'19001_local/alchemy.inp').read_text()
 for k,v in [('random seed',seed),('number of collisions to perform',6000),('snapshot interval',1000)]:
  cfg=re.sub(r'(?m)^([^\n=]*'+re.escape(k)+r'\s*=)[^\n]*$',lambda m:m[1]+'  '+str(v),cfg)
 (p/'alchemy.inp').write_text(cfg)
 env={**os.environ,'TERM':'dumb','YUAN_PARTICLE_MODE':'local','YUAN_FORCE':'material','YUAN_PARTICLE_STATE':'state','YUAN_RESIDUE':mode}
 bin=ROOT/'upstream/AlChemy/LambdaReactor/ALCHEMY_RESIDUE'
 with (p/'events.log').open('w') as o,(p/'stderr.log').open('w') as e:
  proc=subprocess.run([str(bin)],cwd=p,env=env,stdout=o,stderr=e,timeout=45)
 assert proc.returncode==0
 assert (p/'world0').read_bytes()==(p/'state').read_bytes()
 active=load(p/'world0');res=[];original=set(active);new=set();used=set();t=-1
 for l in (p/'events.log').open():
  l=l.rstrip('\n')
  if l.startswith('EVENT: '):
   t,a,b,v,ok,ext=map(int,l.split()[1:])
   if t>=6000:break
  elif l.startswith('MISS: '):
   t=int(l.split()[1])
   if t>=6000:break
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
 assert active==load(p/'world6') and res==load(p/'world6.residue')
 (p/'products.json').write_text(json.dumps(sorted(new),separators=(',',':')))
 (p/'initial_terms.json').write_text(json.dumps(sorted(original),separators=(',',':')))
 return dict(seed=seed,mode=mode,new=len(new),reused=len(used),final=len(set(active)),path=p.name)
if __name__=='__main__':
 materials=standard_material()
 jobs=[(s,m,materials) for s,m in itertools.product(range(22001,22007),('local','closed'))]
 t=time.monotonic()
 with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:rows=list(ex.map(run_small,jobs))
 (BASE/'small_results.json').write_text(json.dumps(rows,separators=(',',':')))
 print('seconds',time.monotonic()-t)
 for r in rows:print(r)
