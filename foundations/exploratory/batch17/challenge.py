from history import *
import random
def run_challenge(job):
 seed,past,arrangement,field=job
 src=pathlib.Path(f'{seed}_{past}');p=pathlib.Path(f'probe_{seed}_{past}_{arrangement}_{field}');p.mkdir(exist_ok=True)
 rows=[l.split(' ',3) for l in (src/'world8').read_text().splitlines()]
 names=[r[3] for r in rows]
 if arrangement=='shuffle':random.Random(seed+3000).shuffle(names)
 (p/'state').write_text(''.join(' '.join(r[:3]+[x])+'\n' for r,x in zip(rows,names)))
 (p/'initial').write_bytes((src/'initial').read_bytes())
 cfg=(src/'alchemy.inp').read_text()
 for k,v in [('random seed',seed+4000),('number of collisions to perform',750),('snapshot interval',250)]:
  cfg=re.sub(r'(?m)^([^\n=]*'+re.escape(k)+r'\s*=)[^\n]*$',lambda m:m[1]+'  '+str(v),cfg)
 (p/'alchemy.inp').write_text(cfg)
 env={**os.environ,'YUAN_PARTICLE_MODE':'local','YUAN_FORCE':'material','YUAN_PARTICLE_STATE':'state','YUAN_FIELD':str(field),'YUAN_WASH':'10000'}
 with (p/'events.log').open('w') as o,(p/'stderr.log').open('w') as e:
  r=subprocess.run([str(BIN)],cwd=p,env=env,stdout=o,stderr=e,timeout=20)
 assert r.returncode==0
 xy,ids=snap(p,0)
 assert ids==[ident(x) for x in names] and np.array_equal(xy,np.array([[float(r[1]),float(r[2])] for r in rows]))
 trace=[dict(t=i*250,**read(p,i)) for i in range(4)]
 events=0;t=-1;accepted=0
 for l in (p/'events.log').open():
  if l.startswith(('EVENT: ','MISS: ')):
   t=int(l.split()[1])
   if t>=750:break
   events+=1
   if l.startswith('EVENT: '):accepted+=int(l.split()[-1])
 assert events==750
 return dict(seed=seed,past=past,arrangement=arrangement,field=field,accepted=accepted,trace=trace)
if __name__=='__main__':
 seed=int(sys.argv[1]);jobs=list(itertools.product([seed],(-.45,.45),('native','shuffle'),(0.,.45)))
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:rows=list(ex.map(run_challenge,jobs))
 pathlib.Path(f'challenge{seed}.json').write_text(json.dumps(rows,indent=2))
 for a in ('native','shuffle'):
  for past in (-.45,.45):
   z=[x for x in rows if x['past']==past and x['arrangement']==a]
   print(seed,past,a,'response',[round(z[1]['trace'][i]['centered']-z[0]['trace'][i]['centered'],5) for i in (1,2,3)],'accepted',[x['accepted'] for x in z])
