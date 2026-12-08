from material_run import *
def context():
 raw=[r'\n.\f.\x.((n)\y.(f)(f)(f)y)x',r'\f.\g.\x.(f)(g)x']+[num(n) for n in (2,3,5,7)]
 out=execute([(r'\x.x',x) for x in raw],'new_context')
 assert execute([(out[0],num(n)) for n in inputs],'tripler')==[num(3*n) for n in inputs]
 return out
def extend(job):
 seed,mode,ctx=job;src=BASE/'small_22006_local';p=BASE/f'extend_{seed}_{mode}';p.mkdir(exist_ok=True)
 (p/'state').write_bytes((src/'world6').read_bytes())
 (p/'initial').write_bytes((src/'initial').read_bytes())
 rows=[l.split(' ',3) for l in (src/'world6.residue').read_text().splitlines()]
 if mode=='new_context':
  rng=random.Random(seed+23000)
  for i in rng.sample(range(256),96):rows[i][3]=ctx[rng.randrange(len(ctx))]
 (p/'residue_state').write_text(''.join(' '.join(x)+'\n' for x in rows))
 cfg=(src/'alchemy.inp').read_text()
 for k,v in [('random seed',seed),('number of collisions to perform',3000),('snapshot interval',500)]:
  cfg=re.sub(r'(?m)^([^\n=]*'+re.escape(k)+r'\s*=)[^\n]*$',lambda m:m[1]+'  '+str(v),cfg)
 (p/'alchemy.inp').write_text(cfg)
 env={**os.environ,'TERM':'dumb','YUAN_PARTICLE_MODE':'local','YUAN_FORCE':'material','YUAN_PARTICLE_STATE':'state','YUAN_RESIDUE':'local','YUAN_RESIDUE_STATE':'residue_state'}
 bin=ROOT/'upstream/AlChemy/LambdaReactor/ALCHEMY_RESIDUE'
 with (p/'events.log').open('w') as o,(p/'stderr.log').open('w') as e:
  proc=subprocess.run([str(bin)],cwd=p,env=env,stdout=o,stderr=e,timeout=45)
 assert proc.returncode==0
 assert (p/'world0').read_bytes()==(p/'state').read_bytes() and (p/'world0.residue').read_bytes()==(p/'residue_state').read_bytes()
 active=load(p/'world0');res=load(p/'world0.residue');original=set(active+res);new=set()
 verified=json.loads((BASE/'verified_terms.json').read_text())
 keep={x['term'] for x in verified if x['poly'] in (['1','0','0'],['0','4','0'])}&set(active)
 assert len(keep)==2
 old_uses=collections.Counter();new_from_old=set();t=-1
 for l in (p/'events.log').open():
  l=l.rstrip('\n')
  if l.startswith('EVENT: '):
   t,a,b,v,ok,ext=map(int,l.split()[1:])
   if t>=3000:break
  elif l.startswith('MISS: '):
   t=int(l.split()[1])
   if t>=3000:break
  elif t>=0 and l.startswith('OP1: '):assert l[5:]==active[a]
  elif t>=0 and l.startswith('OP2: '):
   bx=l[5:];assert bx==(res[b] if ext else active[b])
  elif t>=0 and l.startswith('DEL: '):assert l[5:]==active[v]
  elif t>=0 and l.startswith('ADD: '):
   prod=l[5:];parents={active[a],bx}&keep
   for x in parents:old_uses[ident(x)]+=1
   if prod not in original:
    new.add(prod)
    if parents:new_from_old.add(prod)
  elif t>=0 and l.startswith('RES: '):
   _,i,s=l.split(' ',2);i=int(i);assert s==active[v];res[i]=s;active[v]=prod
 assert active==load(p/'world6') and res==load(p/'world6.residue')
 (p/'products.json').write_text(json.dumps(sorted(new),separators=(',',':')))
 (p/'initial_terms.json').write_text(json.dumps(sorted(original),separators=(',',':')))
 return dict(seed=seed,mode=mode,old_uses=dict(old_uses),old_products=len(new_from_old),active_retained=len(set(active)&keep),residue_retained=len(set(res)&keep),new=len(new),path=p.name)
if __name__=='__main__':
 ctx=context()
 jobs=[(s,m,ctx) for s,m in itertools.product(range(23001,23009),('native','new_context'))]
 t=time.monotonic()
 with concurrent.futures.ThreadPoolExecutor(max_workers=16) as ex:rows=list(ex.map(extend,jobs))
 (BASE/'extension_results.json').write_text(json.dumps(rows,separators=(',',':')))
 print('seconds',time.monotonic()-t)
 for r in rows:print(r)
