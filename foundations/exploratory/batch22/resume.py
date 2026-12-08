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
 seed,mode,ratio,steps,checkpoint,output,shuffle=job;r=random.Random(seed);tt=Terms();cells=[[] for _ in range(C)]
 if checkpoint:
  data=json.loads(pathlib.Path(checkpoint).read_text())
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
  if shuffle:
   names=[x for c in cells for x in c]
   random.Random(seed+80000).shuffle(names)
   k=0
   for c in cells:
    n=len(c);c[:]=names[k:k+n];k+=n
 else:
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
 for step in range(steps):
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
 path=pathlib.Path(output);path.mkdir(parents=True,exist_ok=True)
 (path/'library.json').write_text(json.dumps(sorted(tt.show(x) for x in ever),separators=(',',':')))
 (path/'state.json').write_text(json.dumps(dict(cells=[[tt.show(x) for x in c] for c in cells],rng=r.getstate(),seed=seed,mode=mode,ratio=ratio,t=steps+(data['t'] if checkpoint else 0)),separators=(',',':')))
 return dict(seed=seed,mode=mode,ratio=ratio,trace=trace,flows=dict(flows),novel=len(born),reused=len(reused),regens=sum(regen.values()),regenerated_types=len(regen),regens_final=sum(x in counts for x in regen),final_types=[(tt.show(x),n) for x,n in counts.items() if tt.size[x]>=4])

if __name__=='__main__':
 base=ROOT.parent/'resume';base.mkdir(exist_ok=True)
 a=base/'half';b=base/'exact'
 run((27002,'local',.25,15000,None,str(a),False))
 run((27002,'local',.25,15000,str(a/'state.json'),str(b),False))
 expected=json.loads((ROOT/'27002_local_0.25/state.json').read_text())
 actual=json.loads((b/'state.json').read_text())
 assert actual==expected,(actual['t'],expected['t'])
 print('exact checkpoint replay verified',actual['t'],flush=True)
 jobs=[(seed,'local',.25,15000,str(ROOT/f'{seed}_local_0.25/state.json'),str(base/f'{seed}_{m}'),m=='shuffle') for seed,m in itertools.product(range(27001,27013),('native','shuffle'))]
 with ProcessPoolExecutor(max_workers=18) as ex:rows=list(ex.map(run,jobs))
 (base/'results.json').write_text(json.dumps(rows,separators=(',',':')))
 for m in (0,1):
  z=rows[m::2];print(('native','shuffle')[m],'runs',len(z),'redexes',sum(sum(x['flows'].get(k,0) for k in 'SKI') for x in z),'S',sum(x['flows'].get('S',0) for x in z),'complex',sum(x['trace'][-1]['complex_mass'] for x in z)/len(z))
