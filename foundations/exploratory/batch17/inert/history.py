import os,sys,re,json,pathlib,subprocess,itertools,concurrent.futures,collections,numpy as np
ROOT=pathlib.Path('/home/ubuntu/yuan-foundations')
sys.path.insert(0,str(ROOT/'batch16/alchemy'))
from physics import snap,ident,measure,BIN
def read(path,n):
 rows=[l.split(' ',3) for l in (path/f'world{n}').read_text().splitlines()]
 xy=np.array([[float(x[1]),float(x[2])] for x in rows]);names=[x[3] for x in rows]
 q=np.array([(s.count(chr(92))-s.count('('))/(s.count(chr(92))+s.count('(')+1) for s in names])
 cos=np.cos(xy[:,0]*2*np.pi/16)
 return dict(field=float((q*cos).mean()),centered=float(((q-q.mean())*(cos-cos.mean())).mean()),charge=float(q.mean()),charge_std=float(q.std()),types=len(set(names)),neighbors=measure(xy,[ident(s) for s in names])['neighbors'])
def run(job):
 seed,field=job;src=ROOT/'batch16/alchemy'/f'{seed}_material';p=pathlib.Path(f'{seed}_{field}');p.mkdir(exist_ok=True)
 (p/'state').write_bytes((src/'world8').read_bytes());(p/'initial').write_bytes((src/'initial').read_bytes())
 cfg=(src/'alchemy.inp').read_text()
 for k,v in [('random seed',seed+2000),('number of collisions to perform',4000),('snapshot interval',500)]:
  cfg=re.sub(r'(?m)^([^\n=]*'+re.escape(k)+r'\s*=)[^\n]*$',lambda m:m[1]+'  '+str(v),cfg)
 (p/'alchemy.inp').write_text(cfg)
 with (p/'events.log').open('w') as o,(p/'stderr.log').open('w') as e:
  r=subprocess.run([str(BIN)],cwd=p,env={**os.environ,'YUAN_PARTICLE_MODE':'local','YUAN_FORCE':'material','YUAN_INERT':'1','YUAN_PARTICLE_STATE':'state','YUAN_FIELD':str(field),'YUAN_WASH':'2000'},stdout=o,stderr=e,timeout=40)
 assert r.returncode==0
 assert (p/'world0').read_bytes()==(src/'world8').read_bytes()
 trace=[dict(t=i*500,**read(p,i)) for i in range(9)]
 # Compare exact observed expression replacement sequence to final slots.
 _,ids=snap(p,0);t=-1
 for l in (p/'events.log').open():
  l=l.rstrip('\n')
  if l.startswith('EVENT: '):
   t,a,b,v,ok=map(int,l.split()[1:])
   if t>=4000:break
  elif l.startswith('MISS: '):
   t=int(l.split()[1])
   if t>=4000:break
  elif t>=0 and l.startswith('OP1: '):assert ident(l[5:])==ids[a]
  elif t>=0 and l.startswith('OP2: '):assert ident(l[5:])==ids[b]
  elif t>=0 and l.startswith('DEL: '):assert ident(l[5:])==ids[v]
  elif t>=0 and l.startswith('ADD: '):ids[v]=ident(l[5:])
 assert ids==snap(p,8)[1]
 return dict(seed=seed,field=field,trace=trace)
if __name__=='__main__':
 seed=int(sys.argv[1]);jobs=list(itertools.product([seed],(-.45,0.,.45)))
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:rows=list(ex.map(run,jobs))
 pathlib.Path(f'history{seed}.json').write_text(json.dumps(rows,indent=2))
 for r in rows:print(r['seed'],r['field'],[(x['t'],round(x['field'],4),round(x['centered'],4)) for x in r['trace']])
