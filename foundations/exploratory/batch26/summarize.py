from tracked import *
import hashlib
files=[('screen',list(ROOT.glob('results31*.json'))),('large',list(ROOT.glob('large31*.json'))),('matched',list(ROOT.glob('matched32*.json'))),('control',list(ROOT.glob('control33*.json'))),('tracked',list(ROOT.glob('tracked34*.json')))]
grand=0;updates=0
for name,paths in files:
 rows=[r for p in sorted(paths) for r in json.loads(p.read_text())]
 print(name,len(rows),sum(r['steps'] for r in rows));grand+=len(rows);updates+=sum(r['steps'] for r in rows)
 groups=collections.defaultdict(list)
 for r in rows:groups[str(r.get('regime',''))+'_'+str(r.get('arm',r.get('mode')))].append(r)
 for k,z in groups.items():
  compact=[dict({a:b for a,b in r.items() if a!='trace'},initial=r['trace'][0],final=r['trace'][-1]) for r in z]
  f=ROOT/f'{name}{k}_summary.json';f.write_text(json.dumps(compact,separators=(',',':')))
  if name=='tracked':
   print(k,'mean links',statistics.mean(r['trace'][-1]['links'] for r in z),'probe',dict(sum((collections.Counter(r['probe']) for r in z),collections.Counter())))
   for lag in ('1','5','10'):
    a=sum((collections.Counter(r['total'][lag]) for r in z),collections.Counter())
    print(lag,dict(a),'retention',a['continuous']/a['eligible'],'control',a['causal_control']/a['eligible'])
 print('hashes',[(f.name,hashlib.sha256(f.read_bytes()).hexdigest()) for f in sorted(paths)])
print('grand',grand,updates)
# Verify a saved example in a real tracked active2 trajectory against the recorded edge birth IDs.
for d in sorted((ROOT/'tracked_states').glob('*_active2')):
 exs=json.loads((d/'examples.json').read_text())
 if not exs:continue
 ex=exs[0];states={}
 with gzip.open(d/'trajectory.txt.gz','rt') as f:
  for h,g,x,e,b in snaps(f.read()):
   if h[0] in (ex['t']-100000,ex['t']):states[h[0]]=(g,x,e,b)
 t=ex['t'];g0,x0,e0,b0=states[t-100000];g1,x1,e1,b1=states[t]
 old=ex['old'];new=ex['new'];src=ex['source'];dst=ex['receiver']
 internal=[(i,p,a,b0[i][p]) for i in old for p,a in enumerate(e0[i]) if a>=0]
 assert all(a==e1[i][p] and born==b1[i][p] for i,p,a,born in internal)
 assert dst not in old and e1[dst][2]==src and b1[dst][2]>=t-100000
 assert tuple(old) in comps(e0) and tuple(new) in comps(e1)
 assert ambient_test(ex)==ex['ambient']
 print('verified candidate',d.name,'t',t,'internal births',internal,'control birth',b1[dst][2],'example',ex)
 obj=dict(world=d.name,t0=t-100000,t1=t,old_nodes=old,new_nodes=new,internal=internal,control_birth=b1[dst][2],example=ex,initial=[dict(node=i,gate=g0[i],state=x0[i],inputs=e0[i],birth=b0[i]) for i in old],final=[dict(node=i,gate=g1[i],state=x1[i],inputs=e1[i],birth=b1[i]) for i in new])
 (ROOT/'verified_example.json').write_text(json.dumps(obj,separators=(',',':')))
 break
else:raise AssertionError('no candidate')
