from turnover import *
def extend(job):
 seed,mode=job;src=BASE/f'world_{seed}_{mode}';p=BASE/f'long_{seed}_{mode}';p.mkdir(exist_ok=True)
 for n in ('initial',):(p/n).write_bytes((src/n).read_bytes())
 (p/'state').write_bytes((src/'world6').read_bytes());(p/'residue_state').write_bytes((src/'world6.residue').read_bytes())
 cfg=(src/'alchemy.inp').read_text()
 for k,v in [('random seed',seed+30000),('number of collisions to perform',18000),('snapshot interval',3000)]:
  cfg=re.sub(r'(?m)^([^\n=]*'+re.escape(k)+r'\s*=)[^\n]*$',lambda m:m[1]+'  '+str(v),cfg)
 (p/'alchemy.inp').write_text(cfg)
 env={**os.environ,'TERM':'dumb','YUAN_PARTICLE_MODE':'local','YUAN_FORCE':'material','YUAN_PARTICLE_STATE':'state','YUAN_RESIDUE':'local','YUAN_TURNOVER':mode,'YUAN_RESIDUE_STATE':'residue_state'}
 with (p/'events.log').open('w') as o,(p/'stderr.log').open('w') as e:
  r=subprocess.run([str(BIN)],cwd=p,env=env,stdout=o,stderr=e,timeout=45)
 assert r.returncode==0,(job,r.returncode)
 assert (p/'world0').read_bytes()==(p/'state').read_bytes() and (p/'world0.residue').read_bytes()==(p/'residue_state').read_bytes()
 active=load(p/'world0');res=load(p/'world0.residue');original=set(active+res);new=set();t=-1
 for l in (p/'events.log').open():
  l=l.rstrip('\n')
  if l.startswith(('EVENT: ','MISS: ','SWAP: ')):
   t=int(l.split()[1])
   if t>=18000:break
   if l.startswith('EVENT: '):_,a,b,v,ok,ext=map(int,l.split()[1:])
   elif l.startswith('SWAP: '):
    _,v,q=map(int,l.split()[1:]);active[v],res[q]=res[q],active[v]
  elif t>=0 and l.startswith('OP1: '):assert l[5:]==active[a]
  elif t>=0 and l.startswith('OP2: '):
   bx=l[5:];assert bx==(res[b] if ext else active[b])
  elif t>=0 and l.startswith('DEL: '):assert l[5:]==active[v]
  elif t>=0 and l.startswith('ADD: '):
   prod=l[5:]
   if prod not in original:new.add(prod)
  elif t>=0 and l.startswith('RES: '):
   _,i,s=l.split(' ',2);i=int(i);assert s==active[v];res[i]=s;active[v]=prod
 assert active==load(p/'world6') and res==load(p/'world6.residue'),job
 (p/'products.json').write_text(json.dumps(sorted(new),separators=(',',':')))
 return dict(seed=seed,mode=mode,new=len(new),final=len(set(active)),path=p.name)
if __name__=='__main__':
 seeds=list(map(int,sys.argv[1:]))
 jobs=list(itertools.product(seeds,('baseline','operand','exchange')))
 t=time.monotonic()
 with concurrent.futures.ThreadPoolExecutor(max_workers=18) as ex:rows=list(ex.map(extend,jobs))
 (BASE/f'long{seeds[0]}.json').write_text(json.dumps(rows,separators=(',',':')))
 print(len(rows),'runs',time.monotonic()-t,[(x['seed'],x['mode'],x['new']) for x in rows])
