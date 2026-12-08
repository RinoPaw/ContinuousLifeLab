from mix import *
def analyze(path):
 sa,sb,seed,mode=path.name.split('_');sa,sb,seed=map(int,(sa,sb,seed))
 A,ha,ga=parent(sa);B,hb,gb=parent(sb);known=ha|hb
 ap={ident(x) for x in A};bp={ident(x) for x in B};aa=ap-bp;bb=bp-ap
 t=-1;args=[];product=None;pop=collections.Counter({ident(x):n for x,n in readpop(path/'world0').items()});ever=set(pop);before=set();born=set();bridge=set();lineage=set();events=[]
 for l in (path/'events.log').open():
  l=l.rstrip('\n')
  if l.startswith('coll '):
   t=int(l.split()[1]);args=[];product=None
   if t>=1000:break
   before={x for x,v in pop.items() if v>0}
  elif l.startswith('LAMBDA: '):
   x=ident(l[8:])
   if len(args)<2:args.append(x)
   else:product=x
  elif l.startswith('DEL: '):
   x=ident(l[5:]);assert pop[x]>0;pop[x]-=1
  elif l.startswith('ADD: '):
   x=ident(l[5:])
   if t<0:continue
   if t>=0:
    assert x==product and len(args)==2
    a,b=args;anc=bool({a,b}&lineage)
    if anc and x not in before and x in ever and x in (aa|bb):
     events.append(dict(t=t,a=a,b=b,product=x,direct=bool({a,b}&bridge),parent='A' if x in aa else 'B',core=x in (ga|gb)))
    if x not in known and x not in born:
     if (a in aa and b in bb) or (a in bb and b in aa):bridge.add(x);lineage.add(x)
     elif anc:lineage.add(x)
     born.add(x)
   pop[x]+=1;ever.add(x)
 assert sum(pop.values())==256
 assert {x:n for x,n in pop.items() if n>0}=={ident(x):n for x,n in readpop(path/'world5').items()}
 return dict(path=path.name,bridge=len(bridge),lineage=len(lineage),lineage_final=sum(pop[x]>0 for x in lineage),recoveries=events)
rows=[analyze(p) for p in sorted(pathlib.Path('.').glob('*_*_*_*')) if p.is_dir() and (p/'events.log').exists()]
pathlib.Path('feedback.json').write_text(json.dumps(rows,indent=2))
for r in rows:
 if r['path'].endswith('_mix'):print(r['path'],r['bridge'],r['lineage'],r['lineage_final'],[(e['t'],e['parent'],e['core'],e['direct']) for e in r['recoveries']])
