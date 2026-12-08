import random,collections,itertools,json,time,pathlib,sys
from concurrent.futures import ProcessPoolExecutor
ROOT=pathlib.Path.home()/'yuan-foundations'/'batch22'/'internal'
L=8;C=L*L;T=30000;M=576
class Terms:
 def __init__(self):
  self.nodes=[None]*3;self.ids={};self.size=[1]*3;self.mass=[(1,0,0),(0,1,0),(0,0,1)];self.cache={}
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
 def show(self,t):
  return 'SKI'[t] if t<3 else '('+''.join(self.show(x) for x in self.nodes[t])+')'
def run(job):
 seed,mode,ratio=job;r=random.Random(seed);tt=Terms();cells=[[] for _ in range(C)]
 for t in range(3):
  for _ in range(M//3):cells[r.randrange(C)].append(t)
 initial=(M//3,)*3
 counts=collections.Counter(x for c in cells for x in c);ever=set(counts);born=set();reused=set();regen=collections.Counter();flows=collections.Counter();removed=set()
 def add(c,t):
  cells[c].append(t)
  if not counts[t] and t in ever and t not in removed and tt.size[t]>=4:regen[t]+=1
  counts[t]+=1
  if t not in ever:born.add(t);ever.add(t)
 def pop(c,i):
  t=cells[c][i];cells[c][i]=cells[c][-1];cells[c].pop();counts[t]-=1;removed.add(t)
  if not counts[t]:del counts[t]
  return t
 def check():
  actual=collections.Counter(x for c in cells for x in c);assert counts==actual
  assert tuple(sum(tt.mass[t][i]*n for t,n in counts.items()) for i in range(3))==initial
 def observe(t):
  check();return dict(t=t,molecules=sum(counts.values()),types=len(counts),max_size=max(tt.size[x] for x in counts),complex_mass=sum(tt.size[x]*n for x,n in counts.items() if tt.size[x]>=4)/M,reduction_ready=sum(n for x,n in counts.items() if tt.rewrite(x)))
 trace=[observe(0)]
 for step in range(T):
  removed.clear();c=r.randrange(C)
  if cells[c]:
   j=r.randrange(sum(tt.size[x] for x in cells[c]));i=0
   while j>=tt.size[cells[c][i]]:
    j-=tt.size[cells[c][i]];i+=1
   a=cells[c][i];u=r.random()
   if u<.30:
    x,y=divmod(c,L);dx,dy=r.choice(((1,0),(-1,0),(0,1),(0,-1)))
    b=((x+dx)%L)*L+(y+dy)%L
    if r.random()<1/tt.size[a]:
     t=pop(c,i);cells[b].append(t);counts[t]+=1;flows['move']+=1
   elif u<.30+ratio:
    d=r.randrange(C) if mode=='global' else c
    if len(cells[d])>(c==d):
     j=r.randrange(len(cells[d])-(c==d))
     if c==d and j>=i:j+=1
     b=cells[d][j];reused.update({a,b}&born)
     if c==d:pop(c,max(i,j));pop(c,min(i,j))
     else:pop(c,i);pop(d,j)
     path,x=r.choice(list(tt.sites(a)))
     z=tt.app(x,b) if r.random()<.5 else tt.app(b,x)
     add(c,tt.plug(path,z));flows['join']+=1
   elif u<.80:
    if a>=3:
     path,x=r.choice([(p,t) for p,t in tt.sites(a) if t>=3])
     b,d=tt.nodes[x]
     if r.random()<.5:b,d=d,b
     pop(c,i);add(c,tt.plug(path,b));add(c,d);flows['split']+=1
   elif mode!='inert':
    rules=tt.rewrite(a)
    if rules:
     rule,need,z,rest=r.choice(rules);d=r.randrange(C) if mode=='global' else c
     choices=[] if need<0 else [j for j,x in enumerate(cells[d]) if x==need and (d!=c or i!=j)]
     if need<0 or choices:
      reused.update({a,need}&born)
      if need>=0:
       j=r.choice(choices)
       if c==d:pop(c,max(i,j));pop(c,min(i,j))
       else:pop(c,i);pop(d,j)
      else:pop(c,i)
      add(c,z)
      for v in rest:add(c,v)
      flows[rule]+=1
  if (step+1)%5000==0:trace.append(observe(step+1))
 check()
 path=ROOT/f'{seed}_{mode}_{ratio}';path.mkdir(parents=True,exist_ok=True)
 (path/'library.json').write_text(json.dumps(sorted(tt.show(x) for x in ever),separators=(',',':')))
 (path/'state.json').write_text(json.dumps(dict(cells=[[tt.show(x) for x in c] for c in cells],rng=r.getstate(),seed=seed,mode=mode,ratio=ratio,t=T),separators=(',',':')))
 return dict(seed=seed,mode=mode,ratio=ratio,trace=trace,flows=dict(flows),novel=len(born),reused=len(reused),regens=sum(regen.values()),regenerated_types=len(regen),regens_final=sum(x in counts for x in regen),final_types=[(tt.show(x),n) for x,n in counts.items() if tt.size[x]>=4])
if __name__=='__main__':
 ROOT.mkdir(parents=True,exist_ok=True)
 jobs=list(itertools.product(range(27001,27013),('local','global','inert'),(.25,.42)))
 t=time.monotonic()
 with ProcessPoolExecutor(max_workers=18) as ex:rows=list(ex.map(run,jobs,chunksize=1))
 (ROOT/'results.json').write_text(json.dumps(rows,separators=(',',':')))
 print('runs',len(rows),'steps',len(rows)*T,'seconds',time.monotonic()-t)
 for m in ('local','global','inert'):
  for q in (.25,.42):
   z=[x for x in rows if x['mode']==m and x['ratio']==q]
   print(m,q,'complex mass',sum(x['trace'][-1]['complex_mass'] for x in z)/len(z),'types',sum(x['trace'][-1]['types'] for x in z)/len(z),'redexes',sum(sum(x['flows'].get(k,0) for k in 'SKI') for x in z),'S',sum(x['flows'].get('S',0) for x in z),'regens',sum(x['regens'] for x in z),'max',max(x['trace'][-1]['max_size'] for x in z))
