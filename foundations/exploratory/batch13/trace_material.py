import collections,pathlib,re,json
def snap(path,n):
 pools=[collections.Counter() for _ in range(4)]
 for l in (path/f'world{n}').read_text().splitlines():
  m=re.fullmatch(r'(.*) \{\d+ (\d+) (\d+)\}',l)
  if m:pools[int(m[3])][m[1]]=int(m[2])
 return pools
def overlap(p):
 return [sum(min(p[i][x],p[j][x]) for x in p[i].keys()&p[j].keys()) for i in range(4) for j in range(i+1,4)]
def analyze(path):
 pool=snap(path,0);init=[set(x) for x in pool]
 t=-1;zone=None;other=None;delta=None;pre=None;born=None;deleted=None;events=[];checked=0;strong=set()
 def finish():
  if t<0 or t>=2000:return
  assert all(sum(x.values())==64 for x in pool)
  if born is None:return
  cur=overlap(pool)
  d=[b-a for a,b in zip(pre,cur)]
  k=0;edge_gain=0
  for i in range(4):
   for j in range(i+1,4):
    if {i,j}=={zone,other}:edge_gain=d[k]
    k+=1
  events.append(dict(t=t,cross=zone!=other,net=sum(d),same_edge_gain=edge_gain,formed_shared=sum(1 for j,p in enumerate(pool) if j!=zone and p[born]>0 and delta.get(j,0)==0),new_to_zone=delta.get(zone,0)==0))
 for line in (path/'events.log').open():
  l=line.rstrip('\n')
  if l.startswith('MATERIAL: '):
   s=l.split()
   # material snapshot is logged before PATCH of the next event
   assert overlap(pool)==list(map(int,s[2:])),(path,s[:2])
   checked+=1
  elif l.startswith('PATCH: '):
   finish()
   zone,other=map(int,l.split()[1:]);t+=1;pre=overlap(pool);born=None;deleted=None;delta={}
   if t>=2000:break
  elif t>=0 and l.startswith('DEL: '):
   x=l[5:];assert pool[zone][x]>0
   pool[zone][x]-=1
   if pool[zone][x]==0:del pool[zone][x]
  elif t>=0 and l.startswith('ADD: '):
   born=l[5:]
   # Before-add counts, but after deletion; exact same-species replacement not cross novel.
   delta={j:p[born] for j,p in enumerate(pool)}
   pool[zone][born]+=1
 assert pool==snap(path,4),(path,'final')
 # new material shared with other region: destination had zero copies before add.
 # successful cross event can either strengthen or weaken its own edge.
 return dict(path=path.name,checks=checked,cross_success=sum(e['cross'] for e in events),local_success=sum(not e['cross'] for e in events),cross_edge_gain=sum(e['cross'] and e['same_edge_gain']>0 for e in events),cross_edge_loss=sum(e['cross'] and e['same_edge_gain']<0 for e in events),cross_edge_net=sum(e['same_edge_gain'] for e in events if e['cross']),cross_all_net=sum(e['net'] for e in events if e['cross']),local_all_net=sum(e['net'] for e in events if not e['cross']),initial=overlap(snap(path,0)),final=overlap(pool))
rows=[analyze(p) for p in sorted(pathlib.Path('.').glob('150*_*')) if p.is_dir()]
pathlib.Path('trace_summary.json').write_text(json.dumps(rows,indent=2))
for m in ('material','uniform','reverse'):
 z=[x for x in rows if x['path'].endswith('_'+m)]
 print(m,{k:sum(r[k] for r in z) for k in ('cross_success','cross_edge_gain','cross_edge_loss','cross_edge_net','cross_all_net','local_all_net')}, 'initial',[r['initial'] for r in z],'final',[r['final'] for r in z])
