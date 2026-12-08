from residue_run import *
import random
def prior(p):
 t=-1;args=[];history=set(snap(p/'world0'));recent=set()
 for l in (p/'events.log').open():
  l=l.rstrip('\n')
  if l.startswith(('EVENT: ','MISS: ')):
   t=int(l.split()[1]);args=[]
   if t>=4000:break
  elif t>=0 and l.startswith(('OP1: ','OP2: ')):args.append(ident(l[5:]))
  elif t>=0 and l.startswith('ADD: '):
   x=ident(l[5:]);history.add(x)
   if t>=3000:recent.add((*args,x))
 return history,recent
def probe(job):
 seed,mode=job;src=BASE/f'{seed}_local';p=BASE/f'probe_{seed}_{mode}';p.mkdir(exist_ok=True)
 (p/'state').write_bytes((src/'world4').read_bytes());(p/'initial').write_bytes((src/'initial').read_bytes())
 rows=[l.split(' ',3) for l in (src/'world4.residue').read_text().splitlines()]
 if mode=='shuffle':
  names=[x[3] for x in rows];random.Random(seed).shuffle(names)
  rows=[r[:3]+[x] for r,x in zip(rows,names)]
 elif mode=='foreign':
  alt=19001+(seed-19001+1)%4
  rows=[l.split(' ',3) for l in (BASE/f'{alt}_local/world4.residue').read_text().splitlines()]
 elif mode=='empty':rows=[]
 (p/'residue_state').write_text(''.join(' '.join(x)+'\n' for x in rows))
 cfg=(src/'alchemy.inp').read_text()
 for k,v in [('random seed',seed+1000),('number of collisions to perform',1000),('snapshot interval',500)]:
  cfg=re.sub(r'(?m)^([^\n=]*'+re.escape(k)+r'\s*=)[^\n]*$',lambda m:m[1]+'  '+str(v),cfg)
 (p/'alchemy.inp').write_text(cfg)
 env={**os.environ,'YUAN_PARTICLE_MODE':'local','YUAN_FORCE':'material','YUAN_PARTICLE_STATE':'state','YUAN_RESIDUE':'local','YUAN_RESIDUE_STATE':'residue_state','TERM':'dumb'}
 with (p/'events.log').open('w') as o,(p/'stderr.log').open('w') as e:
  r=subprocess.run([str(BIN)],cwd=p,env=env,stdout=o,stderr=e,timeout=30)
 assert r.returncode==0
 assert (p/'world0').read_bytes()==(p/'state').read_bytes() and (p/'world0.residue').read_bytes()==(p/'residue_state').read_bytes()
 active=snap(p/'world0');res=snap(p/'world0.residue');old=[True]*len(res)
 hist,recent=prior(src);missing=hist-set(active);found=set();reused=set();from_old=set();repeat=0;old_events=0;accepted=0;t=-1
 for l in (p/'events.log').open():
  l=l.rstrip('\n')
  if l.startswith('EVENT: '):
   t,a,b,v,ok,ext=map(int,l.split()[1:])
   if t>=1000:break
   accepted+=ok
  elif l.startswith('MISS: '):
   t=int(l.split()[1])
   if t>=1000:break
  elif t>=0 and l.startswith('OP1: '):assert ident(l[5:])==active[a]
  elif t>=0 and l.startswith('OP2: '):
   bx=ident(l[5:]);assert bx==(res[b] if ext else active[b])
  elif t>=0 and l.startswith('DEL: '):assert ident(l[5:])==active[v]
  elif t>=0 and l.startswith('ADD: '):
   prod=ident(l[5:]);repeat+=int((active[a],bx,prod) in recent)
   if not ext:reused.update({active[a],bx}&from_old)
   if ext and old[b]:
    old_events+=1;from_old.add(prod)
   if prod in missing:found.add(prod)
  elif t>=0 and l.startswith('RES: '):
   _,i,s=l.split(' ',2);i=int(i);z=ident(s);assert z==active[v]
   if i==len(res):res.append(z);old.append(False)
   else:res[i]=z;old[i]=False
   active[v]=prod
 assert active==snap(p/'world2') and res==snap(p/'world2.residue')
 return dict(seed=seed,mode=mode,accepted=accepted,repeat=repeat,missing_recovered=len(found),old_events=old_events,old_products=len(from_old),old_products_reused=len(reused))
if __name__=='__main__':
 jobs=list(itertools.product(range(19001,19005),('native','shuffle','foreign','empty')))
 with concurrent.futures.ThreadPoolExecutor(max_workers=16) as ex:rows=list(ex.map(probe,jobs))
 (BASE/'probes.json').write_text(json.dumps(rows,separators=(',',':')))
 for m in ('native','shuffle','foreign','empty'):
  z=[r for r in rows if r['mode']==m];print(m,{k:sum(x[k] for x in z) for k in ('accepted','repeat','missing_recovered','old_events','old_products','old_products_reused')})
