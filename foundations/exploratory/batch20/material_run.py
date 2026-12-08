from assay import *
import random,re
# Generic composition and two elementary numerical transformations.
raw=[
 r'\f.\g.\x.(f)(g)x',
 r'\x.x',
 r'\x.\y.x',
 r'\x.\y.\z.((x)z)(y)z',
 r'\n.\f.\x.(f)((n)f)x',
 r'\n.\f.\x.((n)\y.(f)(f)y)x',
 r'\f.\x.\y.((f)y)x',
 r'\f.\x.((f)x)x',
]
def standard_material():
 out=execute([(r'\x.x',x) for x in raw],'materials')
 assert len(out)==8 and all(x!='NULL' for x in out)
 s,d=execute([(out[4],num(3)),(out[5],num(3))],'check_arith')
 assert s==num(4) and d==num(6),(s,d)
 b1=execute([(out[0],out[4])],'check_comp1')[0]
 b2=execute([(b1,out[5])],'check_comp2')[0]
 assert execute([(b2,num(n)) for n in inputs],'check_comp3')==[num(2*n+1) for n in inputs]
 return out
def run(job):
 seed,mode,materials=job;src=OLD/f'{seed}_local';p=BASE/f'material_{seed}_{mode}';p.mkdir(exist_ok=True)
 for f in ('initial',):(p/f).write_bytes((src/f).read_bytes())
 (p/'state').write_bytes((src/'world4').read_bytes())
 rows=[l.split(' ',3) for l in (src/'world4.residue').read_text().splitlines()]
 rng=random.Random(seed+21000)
 n={'native':0,'sparse':64,'dense':192}[mode]
 for i in rng.sample(range(256),n):rows[i][3]=materials[rng.randrange(len(materials))]
 (p/'residue_state').write_text(''.join(' '.join(x)+'\n' for x in rows))
 cfg=(src/'alchemy.inp').read_text()
 for k,v in [('random seed',seed+3000),('number of collisions to perform',6000),('snapshot interval',1000)]:
  cfg=re.sub(r'(?m)^([^\n=]*'+re.escape(k)+r'\s*=)[^\n]*$',lambda m:m[1]+'  '+str(v),cfg)
 (p/'alchemy.inp').write_text(cfg)
 env={**os.environ,'TERM':'dumb','YUAN_PARTICLE_MODE':'local','YUAN_FORCE':'material','YUAN_PARTICLE_STATE':'state','YUAN_RESIDUE':'local','YUAN_RESIDUE_STATE':'residue_state'}
 bin=ROOT/'upstream/AlChemy/LambdaReactor/ALCHEMY_RESIDUE'
 with (p/'events.log').open('w') as o,(p/'stderr.log').open('w') as e:
  r=subprocess.run([str(bin)],cwd=p,env=env,stdout=o,stderr=e,timeout=45)
 assert r.returncode==0
 assert (p/'world0').read_bytes()==(p/'state').read_bytes() and (p/'world0.residue').read_bytes()==(p/'residue_state').read_bytes()
 active=load(p/'world0');res=load(p/'world0.residue');born=set();original=set(active+res);new=set();reused=set();primitive=set(materials);hits=0;t=-1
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
   prod=l[5:]
   if not ext:reused.update({active[a],bx}&new)
   if active[a] in primitive or bx in primitive:hits+=1
   if prod not in original:new.add(prod)
   born.add(prod)
  elif t>=0 and l.startswith('RES: '):
   _,i,s=l.split(' ',2);i=int(i);assert s==active[v];res[i]=s;active[v]=prod
 assert active==load(p/'world6') and res==load(p/'world6.residue')
 # All distinct products, including extinct ones, get the independent assay.
 (p/'products.json').write_text(json.dumps(sorted(new),separators=(',',':')))
 (p/'initial_terms.json').write_text(json.dumps(sorted(original),separators=(',',':')))
 return dict(seed=seed,mode=mode,new=len(new),reused=len(reused),primitive_events=hits,final=len(set(active)),path=p.name)
if __name__=='__main__':
 materials=standard_material()
 (BASE/'materials.json').write_text(json.dumps(materials))
 jobs=[(s,m,materials) for s,m in itertools.product(range(19001,19005),('native','sparse','dense'))]
 t=time.monotonic()
 with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:rows=list(ex.map(run,jobs))
 (BASE/'material_results.json').write_text(json.dumps(rows,separators=(',',':')))
 print('seconds',time.monotonic()-t)
 for r in rows:print(r)
