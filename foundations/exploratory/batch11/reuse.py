import sys,pathlib,json,collections,itertools,re,subprocess,concurrent.futures
ROOT=pathlib.Path('/home/ubuntu/yuan-foundations')
OLD=ROOT/'batch10/alchemy'
sys.path.insert(0,str(OLD))
from mix import parent,ident,readpop,BIN
def choose():
 choices=[]
 for r in json.loads((OLD/'feedback.json').read_text()):
  if not r['path'].endswith('_mix'):continue
  p=OLD/r['path'];a,b,_,_=p.name.split('_');A,ha,ga=parent(int(a));B,hb,gb=parent(int(b));known=ha|hb
  pop={ident(s):(s,n) for s,n in readpop(p/'world5').items()}
  for e in r['recoveries']:
   a,b,c=[e[k] for k in ('a','b','product')]
   if a not in pop or b not in pop:continue
   for x in sorted({a,b}-known):
    if a==b:continue
    y=b if x==a else a
    if pop[x][1]>4:continue
    controls=[z for z,(s,n) in pop.items() if z in known and z not in (a,b,c) and n==pop[x][1]]
    if not controls:continue
    z=min(controls,key=lambda z:(abs(len(pop[z][0])-len(pop[x][0])),z))
    dist=abs(len(pop[z][0])-len(pop[x][0]))
    if dist>30:continue
    choices.append(dict(path=p.name,event=e,support=x,partner=y,target=c,control=z,distance=dist,pair_mass=pop[x][1]*pop[y][1],copies=pop[x][1],target_copies=pop.get(c,('',0))[1]))
 chosen=[]
 for prefix in ('111_222','333_444'):
  opts=[r for r in choices if r['path'].startswith(prefix)]
  for r in sorted(opts,key=lambda r:(-r['event']['core'],-r['pair_mass'],r['distance'],r['path'],r['support'])):
   if all(r['path']!=z['path'] for z in chosen):
    chosen.append(r)
    if len([z for z in chosen if z['path'].startswith(prefix)])==2:break
 return chosen
def run(job):
 idx,case,seed,mode=job
 source=OLD/case['path'];pop={ident(s):(s,n) for s,n in readpop(source/'world5').items()}
 support,partner,target,ctrl=[case[k] for k in ('support','partner','target','control')]
 counts={x:n for x,(s,n) in pop.items()}
 donor=min((x for x in counts if x not in (support,partner,target,ctrl)),key=lambda x:(len(pop[x][0]),x))
 removed=counts.pop(target,0)
 removed+=counts.pop(support if mode=='drop' else ctrl)
 counts[donor]+=removed
 assert sum(counts.values())==256
 path=pathlib.Path(f'case{idx}_{seed}_{mode}');path.mkdir(exist_ok=True)
 (path/'initial').write_text(''.join(f'{pop[x][0]} {{{i} {n} 0}}\n' for i,(x,n) in enumerate(sorted(counts.items()),1)))
 cfg=(source/'alchemy.inp').read_text()
 for k,v in [('random seed',seed),('file with initial objects','initial'),('number of collisions to perform',1500),('snapshot interval',500)]:
  cfg=re.sub(r'(?m)^([^\n=]*'+re.escape(k)+r'\s*=)[^\n]*$',lambda m:m[1]+'  '+str(v),cfg)
 (path/'alchemy.inp').write_text(cfg)
 with (path/'events.log').open('w') as o,(path/'stderr.log').open('w') as e:
  p=subprocess.run([str(BIN)],cwd=path,stdout=o,stderr=e,timeout=40)
 assert p.returncode==0
 assert {ident(s):n for s,n in readpop(path/'world0').items()}==counts
 t=-1;args=[];first=None;births=0;via=0;reacquired=None
 for l in (path/'events.log').open():
  l=l.rstrip('\n')
  if l.startswith('coll '):
   t=int(l.split()[1]);args=[]
   if t>=1500:break
  elif t>=0 and l.startswith('LAMBDA: '):
   if len(args)<2:args.append(ident(l[8:]))
  elif t>=0 and l.startswith('ADD: '):
   x=ident(l[5:])
   if x==support and reacquired is None:reacquired=t
   if x==target:
    births+=1
    if first is None:first=t
    if support in args:via+=1
 return dict(case=idx,seed=seed,mode=mode,first=first,births=births,via_support=via,support_regenerated=reacquired,donor=donor)
if __name__=='__main__':
 cases=choose();pathlib.Path('cases.json').write_text(json.dumps(cases,indent=2))
 idx=int(sys.argv[1]);print(cases[idx],flush=True)
 jobs=[(idx,cases[idx],s,m) for s,m in itertools.product((11001,11002,11003,11004),('drop','control'))]
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:rows=list(ex.map(run,jobs))
 pathlib.Path(f'results{idx}.json').write_text(json.dumps(rows,indent=2))
 print(rows)
