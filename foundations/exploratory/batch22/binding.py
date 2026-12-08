import sys,pathlib
sys.path.insert(0,'/mnt/c/Users/rino/yuan-foundations/batch21')
from turnover import *
PREV=BASE;BASE=ROOT/'batch22'
BIN=ROOT/'upstream/AlChemy/LambdaReactor/ALCHEMY_BINDING'
def run_bind(job):
 seed,mode,materials=job;src=PREV/f'world_{seed}_operand';p=BASE/f'bind_{seed}_{mode}';p.mkdir(exist_ok=True)
 (p/'initial').write_bytes((src/'initial').read_bytes())
 (p/'state').write_bytes((src/'world6').read_bytes());(p/'residue_state').write_bytes((src/'world6.residue').read_bytes())
 (p/'feed').write_text('\n'.join(materials)+'\n')
 cfg=(src/'alchemy.inp').read_text()
 for k,v in [('random seed',seed+50000),('number of collisions to perform',12000),('snapshot interval',2000)]:
  cfg=re.sub(r'(?m)^([^\n=]*'+re.escape(k)+r'\s*=)[^\n]*$',lambda m:m[1]+'  '+str(v),cfg)
 (p/'alchemy.inp').write_text(cfg)
 env={**os.environ,'TERM':'dumb','YUAN_PARTICLE_MODE':'local','YUAN_FORCE':'material','YUAN_PARTICLE_STATE':'state','YUAN_RESIDUE':'local','YUAN_TURNOVER':'operand','YUAN_RESIDUE_STATE':'residue_state','YUAN_FEED_FILE':'feed','YUAN_FEED_PERIOD':'100','YUAN_BIND':mode}
 with (p/'events.log').open('w') as o,(p/'stderr.log').open('w') as e:
  proc=subprocess.run([str(BIN)],cwd=p,env=env,stdout=o,stderr=e,timeout=60)
 assert proc.returncode==0,(job,proc.returncode)
 assert (p/'world0').read_bytes()==(p/'state').read_bytes() and (p/'world0.residue').read_bytes()==(p/'residue_state').read_bytes()
 active=load(p/'world0');res=load(p/'world0.residue');original=set(active+res+materials);new=set();t=-1;partners={};binds=breaks=linked=accepted=0
 for l in (p/'events.log').open():
  l=l.rstrip('\n')
  if l.startswith(('EVENT: ','MISS: ','FEED: ','BIND: ','BREAK: ')):
   t=int(l.split()[1])
   if t>=12000:break
   if l.startswith('EVENT: '):
    _,a,b,v,ok,ext=map(int,l.split()[1:]);accepted+=ok;linked+=int(ok and not ext and partners.get(a)==b)
   elif l.startswith('FEED: '):
    _,_,q,s=l.split(' ',3);res[int(q)]=s
   elif l.startswith('BIND: '):
    _,i,j=map(int,l.split()[1:]);assert i!=j and i not in partners and j not in partners;partners[i]=j;partners[j]=i;binds+=1
   elif l.startswith('BREAK: '):
    _,i,j=map(int,l.split()[1:]);assert partners.pop(i)==j and partners.pop(j)==i;breaks+=1
  elif t>=0 and l.startswith('OP1: '):assert l[5:]==active[a]
  elif t>=0 and l.startswith('OP2: '):assert l[5:]==(res[b] if ext else active[b])
  elif t>=0 and l.startswith('DEL: '):assert l[5:]==active[v]
  elif t>=0 and l.startswith('ADD: '):
   prod=l[5:]
   if prod not in original:new.add(prod)
  elif t>=0 and l.startswith('RES: '):
   _,i,s=l.split(' ',2);i=int(i);assert s==active[v];res[i]=s;active[v]=prod
 assert active==load(p/'world6') and res==load(p/'world6.residue'),job
 assert {tuple(map(int,l.split())) for l in (p/'world6.bonds').read_text().splitlines()}=={(i,j) for i,j in partners.items() if i<j}
 assert binds-breaks==len(partners)//2
 (p/'products.json').write_text(json.dumps(sorted(new),separators=(',',':')))
 return dict(seed=seed,mode=mode,new=len(new),accepted=accepted,binds=binds,breaks=breaks,linked=linked,final_bonds=len(partners)//2,path=p.name)
if __name__=='__main__':
 BASE.mkdir(exist_ok=True);materials=standard_material()
 seeds=list(map(int,sys.argv[1:]));jobs=[(s,m,materials) for s,m in itertools.product(seeds,('none','loose','tether','soft','site'))]
 t=time.monotonic()
 with concurrent.futures.ThreadPoolExecutor(max_workers=18) as ex:rows=list(ex.map(run_bind,jobs))
 (BASE/f'results{seeds[0]}.json').write_text(json.dumps(rows,separators=(',',':')))
 print(len(rows),'runs',time.monotonic()-t,flush=True)
 for r in rows:print(r,flush=True)
