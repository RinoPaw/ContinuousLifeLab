import random,collections,itertools,json,time,pathlib,sys
from concurrent.futures import ProcessPoolExecutor
ROOT=pathlib.Path.home()/'yuan-foundations'/'batch24'/'intervention'
L=16;C=L*L;T=200000;M=2304
class Terms:
 def __init__(self):
  self.nodes=[None]*3;self.ids={};self.size=[1]*3;self.mass=[(1,0,0),(0,1,0),(0,0,1)];self.cache={};self.cuts={};self.rule_cache={}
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
 def rules(self,t):
  if t in self.rule_cache:return self.rule_cache[t]
  pairs=set()
  if t>=3:
   a,b=self.nodes[t]
   for x in (a,b):
    if x>=3:pairs.add(self.nodes[x])
    pairs.update(self.rules(x))
  self.rule_cache[t]=tuple(sorted(pairs));return self.rule_cache[t]
 def show(self,t):
  return 'SKI'[t] if t<3 else '('+''.join(self.show(x) for x in self.nodes[t])+')'
def run(job):
 seed,arm,rep,steps=job;mode="native";r=random.Random(seed);tt=Terms()
 src=ROOT.parent/'templates'/f'{seed}_native/state.json'
 data=json.loads(src.read_text())
 def read(s):
  def parse(i):
   if s[i] in 'SKI':return 'SKI'.index(s[i]),i+1
   assert s[i]=='('
   a,j=parse(i+1);b,j=parse(j);assert s[j]==')'
   return tt.app(a,b),j+1
  a,j=parse(0);assert j==len(s);return a
 cells=[[read(x) for x in c] for c in data['cells']]
 def tup(x):return tuple(map(tup,x)) if isinstance(x,list) else x
 r.seed(seed+rep*100000+40000)
 counts=collections.Counter(x for c in cells for x in c);ever=set(counts);initial=set(counts)
 carriers=collections.Counter()
 for x,n in counts.items():
  for q in tt.rules(x):
   if sum(tt.mass[q[0]])+sum(tt.mass[q[1]])==3:carriers[q]+=n
 candidates=[(a,b) for a in carriers for b in carriers if a!=b and tt.mass[tt.app(*a)]==tt.mass[tt.app(*b)] and carriers[a]>=3 and carriers[b]>=2]
 assert candidates
 target,control=min(candidates,key=lambda ab:(-carriers[ab[0]],abs(carriers[ab[0]]-carriers[ab[1]]),tt.show(tt.app(*ab[0])),tt.show(tt.app(*ab[1]))))
 mask=target if arm=='target' else control if arm=='control' else None
 flows=collections.Counter();events=collections.Counter();first={};catalysts=set();cat_born=set()
 cat_graph=collections.Counter();cat_created=set();cat_used=set();trace=[]
 def add(c,t):
  cells[c].append(t);counts[t]+=1;ever.add(t)
 def pop(c,i):
  t=cells[c][i];cells[c][i]=cells[c][-1];cells[c].pop();counts[t]-=1
  if not counts[t]:del counts[t]
  return t
 def observe(t):
  assert counts==collections.Counter(x for c in cells for x in c)
  assert tuple(sum(tt.mass[t][k]*n for t,n in counts.items()) for k in range(3))==(M//3,)*3
  actual_rules={q for x in counts for q in tt.rules(x)}
  trace.append(dict(t=t,target=sum(n for x,n in counts.items() if target in tt.rules(x)),control=sum(n for x,n in counts.items() if control in tt.rules(x)),types=len(counts),molecules=sum(counts.values()),rule_types=len(actual_rules),carriers=sum(n for x,n in counts.items() if tt.rules(x)),cat_events=flows['cat'],cat_created=len(cat_created),cat_used=len(cat_used),present=len(cat_created&counts.keys()),complex_mass=sum(tt.size[x]*n for x,n in counts.items() if tt.size[x]>=4)/M))
 def tree(v):
  if len(v)==1:return v[0]
  k=r.randrange(1,len(v));return tt.app(tree(v[:k]),tree(v[k:]))
 observe(0)
 for step in range(steps):
  c=r.randrange(C);cell=cells[c]
  if cell:
   j=r.randrange(sum(tt.size[x] for x in cell));i=0
   while j>=tt.size[cell[i]]:j-=tt.size[cell[i]];i+=1
   a=cell[i];u=r.random()
   if u<.25:
    x,y=divmod(c,L);dx,dy=r.choice(((1,0),(-1,0),(0,1),(0,-1)))
    d=((x+dx)%L)*L+(y+dy)%L
    if r.random()<1/tt.size[a]:
     t=pop(c,i);add(d,t);flows['move']+=1
   elif u<.45:
    if len(cell)>1:
     j=r.randrange(len(cell)-1)
     if j>=i:j+=1
     b=cell[j];path,x=r.choice(list(tt.sites(a)))
     z=tt.plug(path,tt.app(x,b) if r.random()<.5 else tt.app(b,x))
     pop(c,max(i,j));pop(c,min(i,j));add(c,z);flows['join']+=1
   elif u<.65:
    if a>=3:
     path,x=r.choice([(p,t) for p,t in tt.sites(a) if t>=3]);b,d=tt.nodes[x]
     if r.random()<.5:b,d=d,b
     pop(c,i);add(c,tt.plug(path,b));add(c,d);flows['split']+=1
   elif u<.80:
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
     if need<0 or choices:
      if need>=0:
       j,left=r.choice(choices);pop(c,max(i,j));pop(c,min(i,j))
       if left>=0:add(c,left)
      else:pop(c,i)
      add(c,z)
      for v in rest:add(c,v)
      flows[rule]+=1
   elif mode!='inert':
    d=r.randrange(C) if mode=='remote' else c
    options=[]
    for j,b in enumerate(cells[d]):
     if d==c and j==i:continue
     for p,q in tt.rules(b):options.append((j,b,p,q))
    if options:
     j,b,p,q=r.choice(options);join=r.random()<.5
     match=tt.app(p,q)
     matches=[path for path,x in tt.sites(a) if x==(p if join else match)]
     if matches:
      donor=-1;left=-1
      if join:
       choices=[]
       for k,x in enumerate(cell):
        if k==i or (d==c and k==j):continue
        if x==q:choices.append((k,-1))
        elif tt.size[x]>tt.size[q]:
         rem=tt.extraction(x).get(q)
         if rem:choices.extend((k,v) for v in rem)
       if choices:donor,left=r.choice(choices)
      if not join or donor>=0:
       flows['matched']+=1
       if (p,q)==mask:
        flows['blocked']+=1
       else:
        flows['target_use']+=int((p,q)==target)
        flows['control_use']+=int((p,q)==control);path=r.choice(matches)
        flip=mode=='random' and r.random()<.5
        if join:
         z=tt.plug(path,tt.app(q,p) if flip else match)
         outputs=[z]+([left] if left>=0 else [])
         inputs=[a,cell[donor]];indices=[i,donor]
        else:
         z=tt.plug(path,q if flip else p);outputs=[z,p if flip else q]
         inputs=[a];indices=[i]
        assert tuple(sum(tt.mass[x][k] for x in outputs) for k in range(3))==tuple(sum(tt.mass[x][k] for x in inputs) for k in range(3))
        if b in cat_created:cat_used.add(b);flows['new_cat_used']+=1
        if a in cat_created:cat_used.add(a)
        catalysts.add(b)
        for z in outputs:
         if z not in ever:
          cat_created.add(z);first[z]=(a,b,p,q,step)
         if tt.rules(z):
          cat_graph[(b,z)]+=1
          if z not in ever:cat_born.add(z)
         events[(b,a,z)]+=1
        for k in sorted(indices,reverse=True):pop(c,k)
        for z in outputs:add(c,z)
        flows['cat']+=1;flows['cat_join' if join else 'cat_split']+=1
  if (step+1)%10000==0:observe(step+1)
 if steps%10000:observe(steps)
 graph=collections.defaultdict(set)
 for b,z in cat_graph:graph[b].add(z)
 reciprocal=sum(1 for b,z in cat_graph if b!=z and b in graph[z])//2
 live=set(counts)
 path=ROOT/f'{seed}_{arm}_{rep}';path.mkdir(parents=True,exist_ok=True)
 (path/'state.json').write_text(json.dumps(dict(cells=[[tt.show(x) for x in c] for c in cells],rng=r.getstate(),seed=seed,mode=mode,t=data['t']+steps),separators=(',',':')))
 (path/'relations.json').write_text(json.dumps(dict(graph=[(tt.show(b),tt.show(z),n) for (b,z),n in cat_graph.items()],events=[(tt.show(b),tt.show(a),tt.show(z),n) for (b,a,z),n in events.items()],first=[(tt.show(z),tt.show(a),tt.show(b),tt.show(p),tt.show(q),t) for z,(a,b,p,q,t) in first.items()]),separators=(',',':')))
 return dict(seed=seed,mode=arm,rep=rep,target=tt.show(tt.app(*target)),control=tt.show(tt.app(*control)),steps=steps,trace=trace,flows=dict(flows),cat_types=len(catalysts),created=len(cat_created),used=len(cat_used),retained=len(cat_created&live),new_carriers=len(cat_born),new_carriers_used=len(cat_born&catalysts),self_edges=sum(b==z for b,z in cat_graph),reciprocal=reciprocal,graph_edges=len(cat_graph))
if __name__=='__main__':
 ROOT.mkdir(parents=True,exist_ok=True)
 seeds=list(map(int,sys.argv[1:]))
 jobs=[(s,m,k,100000) for s,m,k in itertools.product(seeds,('native','target','control'),range(2))]
 t=time.monotonic()
 with ProcessPoolExecutor(max_workers=8) as ex:rows=list(ex.map(run,jobs,chunksize=1))
 (ROOT/f'results{seeds[0]}.json').write_text(json.dumps(rows,separators=(',',':')))
 print('runs',len(rows),'seconds',time.monotonic()-t)
 for m in ('native','target','control'):
  z=[r for r in rows if r['mode']==m]
  print(m,'blocked',sum(r['flows'].get('blocked',0) for r in z),'target_use',sum(r['flows'].get('target_use',0) for r in z),'target carriers initial/final',*[sum(r['trace'][i]['target'] for r in z) for i in (0,-1)],'target carriers mean',sum(sum(x['target'] for x in r['trace'][1:])/10 for r in z)/len(z))
