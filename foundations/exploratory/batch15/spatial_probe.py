from particles import *
def run_probe(job):
 seed,mode=job;src=pathlib.Path(f'{seed}_local');p=pathlib.Path(f'probe_{seed}_{mode}');p.mkdir(exist_ok=True)
 rows=[l.split(' ',3) for l in (src/'world8').read_text().splitlines()]
 names=[r[3] for r in rows]
 if mode=='shuffle':random.Random(seed+8000).shuffle(names)
 (p/'state').write_text(''.join(' '.join(r[:3]+[x])+'\n' for r,x in zip(rows,names)))
 (p/'initial').write_bytes((src/'initial').read_bytes())
 cfg=(src/'alchemy.inp').read_text()
 for k,v in [('random seed',seed+1000),('number of collisions to perform',1000),('snapshot interval',250)]:
  cfg=re.sub(r'(?m)^([^\n=]*'+re.escape(k)+r'\s*=)[^\n]*$',lambda m:m[1]+'  '+str(v),cfg)
 (p/'alchemy.inp').write_text(cfg)
 with (p/'events.log').open('w') as o,(p/'stderr.log').open('w') as e:
  r=subprocess.run([str(BIN)],cwd=p,env={**os.environ,'YUAN_PARTICLE_MODE':'local','YUAN_PARTICLE_STATE':'state'},stdout=o,stderr=e,timeout=20)
 assert r.returncode==0
 xy,ids=snap(p,0);assert ids==[ident(x) for x in names] and np.array_equal(xy,np.array([[float(r[1]),float(r[2])] for r in rows]))
 def events(path,lo,hi):
  args=[];t=-1;out=[]
  for l in (path/'events.log').open():
   l=l.rstrip('\n')
   if l.startswith(('EVENT: ','MISS: ')):
    t=int(l.split()[1]);args=[]
    if t>=hi:break
   elif t>=lo and l.startswith('OP1: '):args.append(ident(l[5:]))
   elif t>=lo and l.startswith('OP2: '):args.append(ident(l[5:]))
   elif t>=lo and l.startswith('ADD: '):
    assert len(args)==2;out.append((*args,ident(l[5:])))
  return out
 previous=set(events(src,3500,4000))
 out=[]
 for t in (250,500,1000):
  es=events(p,0,t);matches=[x for x in es if x in previous]
  out.append(dict(t=t,accepted=len(es),repeated=len(matches),distinct_repeated=len(set(matches)),rate=len(matches)/max(1,len(es))))
 return dict(seed=seed,mode=mode,trace=out)
if __name__=='__main__':
 seeds=list(map(int,sys.argv[1:]));jobs=list(itertools.product(seeds,('native','shuffle')))
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:rows=list(ex.map(run_probe,jobs))
 pathlib.Path(f'probes{seeds[0]}.json').write_text(json.dumps(rows,indent=2))
 for r in rows:print(r)
