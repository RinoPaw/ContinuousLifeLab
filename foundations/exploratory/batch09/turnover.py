import pathlib,collections,hashlib,json,re
def ident(x):return hashlib.sha256(x.encode()).hexdigest()[:24]
def group(events):
 es=[(a,b,c) for _,a,b,c,_,_ in events if c and c not in (a,b)]
 nodes={c for a,b,c in es};f=collections.defaultdict(set);r=collections.defaultdict(set)
 for a,b,c in es:
  for d in (a,b):
   if d in nodes:f[d].add(c);r[c].add(d)
 def reach(a,adj):
  seen={a};todo=[a]
  while todo:
   for b in adj[todo.pop()]-seen:seen.add(b);todo.append(b)
  return seen
 left=set(nodes);gs=[]
 while left:
  x=min(left);g=reach(x,f)&reach(x,r);left-=g
  if len(g)>1:gs.append(g)
 return max(gs,key=lambda g:(len(g),sorted(g)),default=set())
def run(seed):
 p=pathlib.Path(f's{seed}');pop=collections.Counter();dead=set();events=[];bounds={};t=-1;args=[];product=None;resurrect=False;internal=False;before=set();prior_dead=set()
 def finish():
  if t>=0:
   assert len(args)>=2 and sum(pop.values())==256
   events.append((t,*args[:2],product,resurrect,internal))
 with (p/'events.log').open() as f:
  for line in f:
   line=line.rstrip('\n')
   if line.startswith('coll '):
    finish();t=int(line.split()[1]);args=[];product=None;resurrect=False;internal=False
    before={x for x,n in pop.items() if n>0};prior_dead=dead.copy()
    if t%500==0:bounds[t]=pop.copy()
   elif line.startswith('LAMBDA: '):
    x=ident(line[8:])
    if len(args)<2:args.append(x)
    else:product=x
   elif line.startswith('DEL: '):
    x=ident(line[5:]);assert pop[x]>0;pop[x]-=1
    if pop[x]==0:dead.add(x)
   elif line.startswith('ADD: '):
    x=ident(line[5:])
    if t>=0:
     assert x==product
     resurrect=x not in before and x in prior_dead
     internal=x not in args
    pop[x]+=1
 finish();assert len(events)==3001
 windows=[];prev=set()
 for start in range(0,3000,500):
  es=events[start:start+500];g=group(es)
  rec=[e for e in es if e[4] and e[5]]
  past=[e for e in rec if e[3] in prev]
  both=[e for e in past if e[1] in prev and e[2] in prev]
  w=dict(t=start,size=len(g),overlap=len(g&prev),jaccard=len(g&prev)/len(g|prev) if g|prev else 0,recreated=len(rec),previous_group_recreated=len(past),previous_group_both_operands=len(both),prev_present_start=sum(bounds[start][x]>0 for x in prev),prev_present_end=sum(bounds[start+500][x]>0 for x in prev),prev_size=len(prev))
  windows.append(w);prev=g
 return dict(seed=seed,windows=windows,total_recreated=sum(e[4] and e[5] for e in events),total_success=sum(e[3] is not None for e in events))
rows=[run(s) for s in (111,222,333,444)]
pathlib.Path('turnover.json').write_text(json.dumps(rows,indent=2))
for r in rows:
 print(r['seed'],'recreated',r['total_recreated'],'successful',r['total_success'],'groups',[w['size'] for w in r['windows']],'recoveries',sum(w['previous_group_recreated'] for w in r['windows']),'both',sum(w['previous_group_both_operands'] for w in r['windows']))
 print(r['windows'][-1])
