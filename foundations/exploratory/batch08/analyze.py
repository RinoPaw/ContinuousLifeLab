import pathlib,re,collections,hashlib,json
p=pathlib.Path('trace111')
def id(s):return hashlib.sha256(s.encode()).hexdigest()[:24]
# Canonical syntax as printed by reactor. All successful reactions retain
# operands until independent population turnover, not conservative chemistry.
text=(p/'events.log').read_text()
pattern=r'(?m)^coll (\d+) between\nLAMBDA: (.*)\nand\nLAMBDA: (.*)\nyields\n(?:(?:LAMBDA: (.*))|ELASTIC)$'
events=[(int(t),id(a),id(b),id(c) if c else None) for t,a,b,c in re.findall(pattern,text)]
print('events',len(events),'first last',events[0][0],events[-1][0])
assert len(events)==3001
def scc(nodes,edges):
 adj=collections.defaultdict(set);rev=collections.defaultdict(set)
 for a,b in edges:adj[a].add(b);rev[b].add(a)
 def reach(a,g):
  seen={a};todo=[a]
  while todo:
   for b in g[todo.pop()]-seen:seen.add(b);todo.append(b)
  return seen
 left=set(nodes);groups=[]
 while left:
  a=min(left);z=reach(a,adj)&reach(a,rev);left-=z
  if len(z)>1:groups.append(z)
 return groups
trace=[];prev=set()
for t in range(0,3000,500):
 e=[(a,b,c) for n,a,b,c in events if t<=n<t+500 and c and c not in (a,b)]
 count=collections.Counter(e);products={c for a,b,c in e}
 # dependency projection only, does not prove closure or catalyst sufficiency
 edges={(a,c) for a,b,c in e if a in products}|{(b,c) for a,b,c in e if b in products}
 groups=scc(products,edges)
 curr={frozenset(g) for g in groups}
 trace.append(dict(t=t,successful_noncopy=len(e),unique=len(count),repeated=sum(v for v in count.values() if v>1),products=len(products),cyclic_groups=sorted(map(len,groups),reverse=True),retained_exact_groups=len(curr&prev)))
 prev=curr
print(trace)
pathlib.Path('event_summary.json').write_text(json.dumps(dict(events=len(events),windows=trace),indent=2))
