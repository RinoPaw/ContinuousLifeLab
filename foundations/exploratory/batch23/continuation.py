import random,collections,itertools,json,time,pathlib,sys
from concurrent.futures import ProcessPoolExecutor
ROOT=pathlib.Path.home()/'yuan-foundations'/'batch23'/'continuation'
L=16;C=L*L;T=200000;M=2304
class Terms:
 def __init__(self):
  self.nodes=[None]*3;self.ids={};self.size=[1]*3;self.mass=[(1,0,0),(0,1,0),(0,0,1)];self.cache={};self.cuts={}
 def app(self,a,b):
  key=(a,b)
  if key not in self.ids:
   self.ids[key]=len(self.nodes);self.nodes.append(key);self.size.append(self.size[a]+self.size[b]);self.mass.append(tuple(x+y for x,y in zip(self.mass[a],self.mass[b])))
  return self.ids[key]
 def rewrite(self,t):
  if t in self.cache:return self.cache[t]
  out=[]
  if t>=3:
   a,b=self.nodes[t]
   if a==2:out.append(('I',-1,b,(2,)))
   if a>=3:
    h,x=self.nodes[a]
    if h==1:out.append(('K',-1,x,(1,b)))
    if h>=3:
     s,f=self.nodes[h]
     if s==0:out.append(('S',b,self.app(self.app(f,b),self.app(x,b)),(0,)))
   for rule,need,z,rest in self.rewrite(a):out.append((rule,need,self.app(z,b),rest))
   for rule,need,z,rest in self.rewrite(b):out.append((rule,need,self.app(a,z),rest))
  self.cache[t]=out;return out
 def sites(self,t):
  yield (),t
  if t>=3:
   a,b=self.nodes[t]
   for path,x in self.sites(a):yield ((0,b),)+path,x
   for path,x in self.sites(b):yield ((1,a),)+path,x
 def plug(self,path,z):
  for side,sibling in reversed(path):
   z=self.app(z,sibling) if side==0 else self.app(sibling,z)
  return z
 def extraction(self,t):
  if t in self.cuts:return self.cuts[t]
  out=collections.defaultdict(list)
  if t>=3:
   a,b=self.nodes[t];out[a].append(b);out[b].append(a)
   for sub,rest in self.extraction(a).items():
    out[sub].extend(self.app(x,b) for x in rest)
   for sub,rest in self.extraction(b).items():
    out[sub].extend(self.app(a,x) for x in rest)
  self.cuts[t]=dict(out);return self.cuts[t]
 def show(self,t):
  return 'SKI'[t] if t<3 else '('+''.join(self.show(x) for x in self.nodes[t])+')'
def run(job):
 seed,variant,steps=job;mode="extract";r=random.Random(seed);tt=Terms();cells=[[] for _ in range(C)]
 source=ROOT.parent/'extract'/f'{seed}_extract/state.json'
 data=json.loads(source.read_text())
 def read(s):
  def parse(i):
   if s[i] in 'SKI':return 'SKI'.index(s[i]),i+1
   assert s[i]=='('
   a,j=parse(i+1);b,j=parse(j);assert s[j]==')'
   return tt.app(a,b),j+1
  a,j=parse(0);assert j==len(s);return a
 cells=[[read(x) for x in c] for c in data['cells']]
 def tup(x):return tuple(map(tup,x)) if isinstance(x,list) else x
 r.setstate(tup(data['rng']))
 control=random.Random(seed+92000);changes=0
 if variant=='spatial':
  groups=collections.defaultdict(list)
  for i,c in enumerate(cells):
   for j,t in enumerate(c):groups[tt.mass[t]].append((i,j,t))
  for g in groups.values():
   names=[t for _,_,t in g];control.shuffle(names)
   for (i,j,t),z in zip(g,names):
    changes+=int(t!=z);cells[i][j]=z
 elif variant=='topology':
  def build(v):
   if len(v)==1:return v[0]
   k=control.randrange(1,len(v));return tt.app(build(v[:k]),build(v[k:]))
  for c in cells:
   for i,t in enumerate(c):
    if tt.size[t]<3:continue
    tokens=[a for a,n in enumerate(tt.mass[t]) for _ in range(n)]
    control.shuffle(tokens);z=build(tokens);assert tt.mass[z]==tt.mass[t]
    changes+=int(t!=z);c[i]=z
 initial=(M//3,)*3
 counts=collections.Counter(x for c in cells for x in c);initial_types=len(counts);ever=set(counts);births=set();reduction_products=set();regen=collections.Counter();red_regen=collections.Counter();flows=collections.Counter();removed=set();reused=set();donors=set();signatures=[collections.Counter() for _ in range((steps+49999)//50000)]
 def add(c,t,red=False):
  cells[c].append(t)
  if not counts[t] and t in ever and t not in removed and tt.size[t]>=4:
   regen[t]+=1
   if red:red_regen[t]+=1
  counts[t]+=1
  if t not in ever:
   ever.add(t)
   if red:births.add(t)
  if red:reduction_products.add(t)
 def pop(c,i):
  t=cells[c][i];cells[c][i]=cells[c][-1];cells[c].pop();counts[t]-=1;removed.add(t)
  if not counts[t]:del counts[t]
  return t
 def check():
  actual=collections.Counter(x for c in cells for x in c);assert counts==actual
  assert tuple(sum(tt.mass[t][i]*n for t,n in counts.items()) for i in range(3))==initial
 def observe(t):
  check()
  return dict(t=t,molecules=sum(counts.values()),types=len(counts),max_size=max(tt.size[x] for x in counts),complex_mass=sum(tt.size[x]*n for x,n in counts.items() if tt.size[x]>=4)/M,reduction_products=len(reduction_products),born_present=len(births&counts.keys()),flow=dict(flows))
 trace=[observe(0)]
 for step in range(steps):
  removed.clear();c=r.randrange(C)
  if cells[c]:
   j=r.randrange(sum(tt.size[x] for x in cells[c]));i=0
   while j>=tt.size[cells[c][i]]:
    j-=tt.size[cells[c][i]];i+=1
   a=cells[c][i];u=r.random()
   if u<.30:
    x,y=divmod(c,L);dx,dy=r.choice(((1,0),(-1,0),(0,1),(0,-1)))
    d=((x+dx)%L)*L+(y+dy)%L
    if r.random()<1/tt.size[a]:
     t=pop(c,i);cells[d].append(t);counts[t]+=1;flows['move']+=1
   elif u<.55:
    d=c
    if variant!="noassembly" and len(cells[d])>1:
     j=r.randrange(len(cells[d])-1)
     if j>=i:j+=1
     b=cells[d][j];pop(c,max(i,j));pop(c,min(i,j))
     path,x=r.choice(list(tt.sites(a)))
     z=tt.app(x,b) if r.random()<.5 else tt.app(b,x)
     add(c,tt.plug(path,z));flows['join']+=1
   elif u<.80:
    if variant!="noassembly" and a>=3:
     path,x=r.choice([(p,t) for p,t in tt.sites(a) if t>=3]);b,d=tt.nodes[x]
     if r.random()<.5:b,d=d,b
     pop(c,i);add(c,tt.plug(path,b));add(c,d);flows['split']+=1
   elif mode!='inert':
    rules=tt.rewrite(a)
    if rules:
     rule,need,z,rest=r.choice(rules)
     d=c
     if mode=='global' and need>=0:d=r.randrange(C)
     elif mode=='neighbor' and need>=0:
      x,y=divmod(c,L);dx,dy=r.choice(((0,0),(1,0),(-1,0),(0,1),(0,-1)))
      d=((x+dx)%L)*L+(y+dy)%L
     choices=[]
     if need>=0:
      flows['S_attempt']+=1
      for j,x in enumerate(cells[d]):
       if d==c and j==i:continue
       if x==need:choices.append((j,-1))
       elif mode!='free' and tt.size[x]>tt.size[need]:
        rem=tt.extraction(x).get(need)
        if rem:choices.extend((j,v) for v in rem)
     if need<0 or choices:
      reused.update({a}&births)
      if need>=0:
       j,left=r.choice(choices);b=cells[d][j]
       reused.update({b}&births);donors.add(b)
       if c==d:pop(c,max(i,j));pop(c,min(i,j))
       else:pop(c,i);pop(d,j)
       if left>=0:
        add(d,left,True);flows['internal_donor']+=1
       else:flows['free_donor']+=1
      else:pop(c,i)
      signatures[step//50000][(rule,a,need,b if need>=0 else -1,left if need>=0 else -1,z)]+=1
      add(c,z,True)
      for v in rest:add(c,v,True)
      flows[rule]+=1
  if (step+1)%50000==0:trace.append(observe(step+1))
 check()
 path=ROOT/f'{seed}_{variant}';path.mkdir(parents=True,exist_ok=True)
 (path/'state.json').write_text(json.dumps(dict(cells=[[tt.show(x) for x in c] for c in cells],rng=r.getstate(),seed=seed,mode=mode,variant=variant,t=steps+data["t"]),separators=(',',':')))
 (path/'library.json').write_text(json.dumps(dict(all=sorted(tt.show(x) for x in ever if tt.size[x]<=12),reaction=sorted(tt.show(x) for x in reduction_products if tt.size[x]<=12),first_reaction=sorted(tt.show(x) for x in births if tt.size[x]<=12)),separators=(',',':')))
 repeats=[sum(n for k,n in b.items() if k in a) for a,b in zip(signatures,signatures[1:])]
 totals=[sum(b.values()) for b in signatures[1:]]
 return dict(seed=seed,mode=variant,changes=changes,repeats=repeats,repeat_denominators=totals,steps=steps,trace=trace,flows=dict(flows),novel=len(ever)-initial_types,first_reaction=len(births),later_reaction_reuse=len(reused),first_reaction_final=len(births&counts.keys()),regen=sum(regen.values()),red_regen=sum(red_regen.values()),donor_types=len(donors),nodes=len(tt.nodes))
if __name__=='__main__':
 ROOT.mkdir(parents=True,exist_ok=True)
 seeds=list(map(int,sys.argv[1:]))
 jobs=list(itertools.product(seeds,('native','spatial','topology','noassembly'),(200000,)))
 t=time.monotonic()
 with ProcessPoolExecutor(max_workers=20) as ex:rows=list(ex.map(run,jobs,chunksize=1))
 (ROOT/f'results{seeds[0]}.json').write_text(json.dumps(rows,separators=(',',':')))
 print('runs',len(rows),'steps',len(rows)*200000,'seconds',time.monotonic()-t,flush=True)
 for m in ('native','spatial','topology','noassembly'):
  z=[r for r in rows if r['mode']==m]
  print(m,'changed',sum(r['changes'] for r in z),'S',sum(r['flows'].get('S',0) for r in z),'reused',sum(r['later_reaction_reuse'] for r in z),'present',sum(r['first_reaction_final'] for r in z),'repeat',sum(sum(r['repeats']) for r in z)/max(1,sum(sum(r['repeat_denominators']) for r in z)), 'complex',sum(r['trace'][-1]['complex_mass'] for r in z)/len(z),flush=True)

