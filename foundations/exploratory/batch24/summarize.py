import pathlib,json,collections
p=pathlib.Path.home()/'yuan-foundations/batch24'
for name in ('rules','templates'):
 rows=[r for f in sorted((p/name).glob('results*.json')) for r in json.loads(f.read_text())]
 assert len(rows)==48,(name,len(rows))
 for mode in ('native','random','remote','inert'):
  z=[r for r in rows if r['mode']==mode]
  print(name,mode,'runs',len(z),'cat',sum(x['flows'].get('cat',0) for x in z),'novel/used/final',*[sum(x[k] for x in z) for k in ('created','used','retained')],'new carriers used',sum(x['new_carriers_used'] for x in z),'self/reciprocal',*[sum(x[k] for x in z) for k in ('self_edges','reciprocal')])
for mode in ('native','random','remote'):
 candidates=[]
 for d in sorted((p/'templates').glob('*_'+mode)):
  rel=json.loads((d/'relations.json').read_text())
  cells=json.loads((d/'state.json').read_text())['cells']
  counts=collections.Counter(x for c in cells for x in c)
  graph={(a,b):n for a,b,n in rel['graph']}
  for (a,b),n in graph.items():
   if a!=b and a<b and a in counts and b in counts and (b,a) in graph:
    candidates.append((min(n,graph[b,a]),counts[a]+counts[b],d.name,a,b,n,graph[b,a],counts[a],counts[b]))
 print(mode,'live reciprocal pairs',len(candidates),'top',sorted(candidates,reverse=True)[:6])
