import pathlib,collections,hashlib,json,os,re,subprocess,concurrent.futures,itertools
ROOT=pathlib.Path.home()/'yuan-foundations'
BASE=ROOT/'batch19'
BIN=ROOT/'upstream/AlChemy/LambdaReactor/ALCHEMY_RESIDUE'
def ident(s):return hashlib.sha256(s.encode()).hexdigest()[:24]
def snap(p):
 return [ident(l.split(' ',3)[3]) for l in p.read_text().splitlines()]
def run(job):
 seed,mode=job;p=BASE/f'{seed}_{mode}';p.mkdir(exist_ok=True)
 for f in ('state','initial'):(p/f).write_bytes((BASE/'residue'/f).read_bytes())
 cfg=(BASE/'residue/alchemy.inp').read_text()
 for k,v in [('random seed',seed),('number of collisions to perform',4000),('snapshot interval',1000)]:
  cfg=re.sub(r'(?m)^([^\n=]*'+re.escape(k)+r'\s*=)[^\n]*$',lambda m:m[1]+'  '+str(v),cfg)
 (p/'alchemy.inp').write_text(cfg)
 env={**os.environ,'YUAN_PARTICLE_MODE':'local','YUAN_FORCE':'material','YUAN_PARTICLE_STATE':'state','YUAN_RESIDUE':mode,'TERM':'dumb'}
 if True:
  with (p/'events.log').open('w') as o,(p/'stderr.log').open('w') as e:
   r=subprocess.run([str(BIN)],cwd=p,env=env,stdout=o,stderr=e,timeout=45)
  assert r.returncode==0
 assert (p/'world0').read_bytes()==(p/'state').read_bytes()
 active=snap(p/'world0');res=[];ever=set(active);born=set();used=set();retired_sources=0;via_res=0;recovered=0;accepted=0;t=-1
 for l in (p/'events.log').open():
  l=l.rstrip('\n')
  if l.startswith('EVENT: '):
   t,a,b,v,ok,ext=map(int,l.split()[1:])
   if t>=4000:break
   accepted+=ok
  elif l.startswith('MISS: '):
   t=int(l.split()[1])
   if t>=4000:break
  elif t>=0 and l.startswith('OP1: '):assert ident(l[5:])==active[a]
  elif t>=0 and l.startswith('OP2: '):
   bx=ident(l[5:]);assert bx==(res[b] if ext else active[b])
  elif t>=0 and l.startswith('DEL: '):assert ident(l[5:])==active[v]
  elif t>=0 and l.startswith('ADD: '):
   prod=ident(l[5:])
   if ext:
    via_res+=1;retired_sources+=int(bx not in active)
    recovered+=int(prod in ever and prod not in active)
    if prod not in ever:born.add(prod)
   else:used.update({active[a],bx}&born)
   ever.add(prod)
  elif t>=0 and l.startswith('RES: '):
   _,i,s=l.split(' ',2);i=int(i);z=ident(s);assert z==active[v],(seed,mode,t,v,i,z,active[v],l[:100])
   if i==len(res):res.append(z)
   else:res[i]=z
   active[v]=prod
 assert active==snap(p/'world4') and res==snap(p/'world4.residue')
 return dict(seed=seed,mode=mode,accepted=accepted,via_residue=via_res,retired_sources=retired_sources,recovered=recovered,new_residue_products=len(born),later_active_reuse=len(used),final_residue_products=len(set(active)&born),types=len(set(active)))
if __name__=='__main__':
 import sys
 seeds=list(map(int,sys.argv[1:]));jobs=list(itertools.product(seeds,('local','global','closed')))
 with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:rows=list(ex.map(run,jobs))
 (BASE/f'results{seeds[0]}.json').write_text(json.dumps(rows,separators=(',',':')))
 for r in rows:print(r,flush=True)


