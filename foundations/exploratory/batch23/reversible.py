import random,collections,itertools,json,time,pathlib,sys
from concurrent.futures import ProcessPoolExecutor
ROOT=pathlib.Path.home()/'yuan-foundations'/'batch23'/'reversible'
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
 seed,mode,start,steps=job;r=random.Random(seed);tt=Terms();cells=[[] for _ in range(C)]
 if start=='history':
  data=json.loads((ROOT.parent/'extract'/f'{seed}_extract/state.json').read_text())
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
 else:
  for t in range(3):
   for _ in range(M//3):cells[r.randrange(C)].append(t)
 counts=collections.Counter(x for c in cells for x in c);ever=set(counts);initial_types=len(ever);flows=collections.Counter()
 first={};later=set();reactive=set();windows=[];signatures=set();prior=set();new_events=repeat_events=0
 def replace(c,indices,outputs,kind,react=False):
  nonlocal new_events,repeat_events
  inputs=[cells[c][i] for i in indices]
  assert len(set(indices))==len(indices)
  if react:
   later.update(t for t in inputs if t in first)
   sig=(kind,tuple(sorted(inputs)),tuple(sorted(outputs)))
   signatures.add(sig);repeat_events+=int(sig in prior)
   new_events+=1
   reactive.update(outputs)
  for i in sorted(indices,reverse=True):
   x=cells[c][i];cells[c][i]=cells[c][-1];cells[c].pop();counts[x]-=1
   if not counts[x]:del counts[x]
  for x in outputs:
   cells[c].append(x);counts[x]+=1
   if x not in ever:
    ever.add(x)
    if react:first[x]=kind
  flows[kind]+=1
 def observe(t):
  actual=collections.Counter(x for c in cells for x in c);assert actual==counts
  assert tuple(sum(tt.mass[t][i]*n for t,n in counts.items()) for i in range(3))==(M//3,)*3
  return dict(t=t,types=len(counts),molecules=sum(counts.values()),max_size=max(tt.size[x] for x in counts),complex_mass=sum(tt.size[x]*n for x,n in counts.items() if tt.size[x]>=4)/M,flow=dict(flows),first_reactive_present=len(first.keys()&counts.keys()),new_reactive=len(first),reuse=len(later))
 trace=[observe(0)]
 for step in range(steps):
  c=r.randrange(C);cell=cells[c]
  if cell:
   j=r.randrange(sum(tt.size[x] for x in cell));i=0
   while j>=tt.size[cell[i]]:j-=tt.size[cell[i]];i+=1
   a=cell[i];u=r.random()
   if u<.30:
    x,y=divmod(c,L);dx,dy=r.choice(((1,0),(-1,0),(0,1),(0,-1)))
    d=((x+dx)%L)*L+(y+dy)%L
    if r.random()<1/tt.size[a]:
     cell[i]=cell[-1];cell.pop();cells[d].append(a);flows['move']+=1
   elif u<.65:
    rules=tt.rewrite(a)
    if rules:
     rule,need,z,rest=r.choice(rules);choices=[]
     if need>=0:
      for j,x in enumerate(cell):
       if j==i:continue
       if x==need:choices.append((j,-1))
       elif tt.size[x]>tt.size[need]:
        rem=tt.extraction(x).get(need)
        if rem:choices.extend((j,v) for v in rem)
     if need<0:replace(c,[i],[z,*rest],rule,True)
     elif choices:
      j,left=r.choice(choices);replace(c,[i,j],[z,*rest]+([left] if left>=0 else []),rule,True)
   elif mode!='forward':
    inverse=(mode=='reversible' or (mode=='hybrid' and u<.825))
    if inverse:
     rule=r.randrange(3)
     prim=[j for j,x in enumerate(cell) if x==rule and j!=i]
     if prim:
      k=r.choice(prim)
      if rule==2:
       path,x=r.choice(list(tt.sites(a)))
       replace(c,[i,k],[tt.plug(path,tt.app(2,x))],'revI',True)
      elif rule==1:
       ys=[j for j in range(len(cell)) if j!=i and j!=k]
       if ys:
        j=r.choice(ys);path,x=r.choice(list(tt.sites(a)))
        replace(c,[i,k,j],[tt.plug(path,tt.app(tt.app(1,x),cell[j]))],'revK',True)
      else:
       cand=[]
       for path,x in tt.sites(a):
        if x>=3:
         b,d=tt.nodes[x]
         if b>=3 and d>=3:
          f,z=tt.nodes[b];g,w=tt.nodes[d]
          if z==w:cand.append((path,f,g,z))
       if cand:
        path,f,g,z=r.choice(cand)
        q=tt.app(tt.app(tt.app(0,f),g),z)
        replace(c,[i,k],[tt.plug(path,q),z],'revS',True)
    elif r.random()<.5:
     if len(cell)>1:
      j=r.randrange(len(cell)-1)
      if j>=i:j+=1
      path,x=r.choice(list(tt.sites(a)));b=cell[j]
      z=tt.app(x,b) if r.random()<.5 else tt.app(b,x)
      replace(c,[i,j],[tt.plug(path,z)],'join')
    elif a>=3:
     path,x=r.choice([(p,t) for p,t in tt.sites(a) if t>=3]);b,d=tt.nodes[x]
     if r.random()<.5:b,d=d,b
     replace(c,[i],[tt.plug(path,b),d],'split')
  if (step+1)%50000==0:
   trace.append(observe(step+1))
   windows.append(dict(events=new_events,repeat=repeat_events,distinct=len(signatures)))
   prior=signatures;signatures=set();new_events=repeat_events=0
 path=ROOT/f'{seed}_{start}_{mode}';path.mkdir(parents=True,exist_ok=True)
 (path/'state.json').write_text(json.dumps(dict(cells=[[tt.show(x) for x in c] for c in cells],rng=r.getstate(),seed=seed,mode=mode,start=start,t=steps+(data['t'] if start=='history' else 0)),separators=(',',':')))
 (path/'library.json').write_text(json.dumps(dict(all=sorted(tt.show(x) for x in ever if tt.size[x]<=12),first=sorted(tt.show(x) for x in first if tt.size[x]<=12),reactive=sorted(tt.show(x) for x in reactive if tt.size[x]<=12)),separators=(',',':')))
 return dict(seed=seed,mode=mode,start=start,steps=steps,trace=trace,windows=windows,flows=dict(flows),novel=len(ever)-initial_types,reactive_births=len(first),reuse=len(later),present=len(first.keys()&counts.keys()),nodes=len(tt.nodes))
if __name__=='__main__':
 ROOT.mkdir(parents=True,exist_ok=True)
 start=sys.argv[1];seeds=list(map(int,sys.argv[2:]))
 modes=('forward','generic','reversible','hybrid') if start=='history' else ('generic','reversible','hybrid')
 jobs=[(s,m,start,T) for s,m in itertools.product(seeds,modes)]
 t=time.monotonic()
 with ProcessPoolExecutor(max_workers=20) as ex:rows=list(ex.map(run,jobs,chunksize=1))
 (ROOT/f'results_{start}_{seeds[0]}.json').write_text(json.dumps(rows,separators=(',',':')))
 print('runs',len(rows),'steps',len(rows)*T,'seconds',time.monotonic()-t,flush=True)
 for m in modes:
  z=[r for r in rows if r['mode']==m]
  print(m,'forward',sum(sum(r['flows'].get(k,0) for k in 'SKI') for r in z),'reverse',sum(sum(r['flows'].get('rev'+k,0) for k in 'SKI') for r in z),'S',sum(r['flows'].get('S',0) for r in z),'revS',sum(r['flows'].get('revS',0) for r in z),'births',sum(r['reactive_births'] for r in z),'reuse',sum(r['reuse'] for r in z),'final',sum(r['present'] for r in z),'last window',sum(r['windows'][-1]['events'] for r in z),'complex',sum(r['trace'][-1]['complex_mass'] for r in z)/len(z),flush=True)
