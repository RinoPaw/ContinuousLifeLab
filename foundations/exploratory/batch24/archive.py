import pathlib,json,hashlib,collections,statistics
p=pathlib.Path.home()/'yuan-foundations/batch24'
for name in ('rules','templates','intervention'):
 rows=[r for f in sorted((p/name).glob('results*.json')) for r in json.loads(f.read_text())]
 print(name,len(rows),sum(r['steps'] for r in rows))
 for mode in sorted(set(r['mode'] for r in rows)):
  z=[r for r in rows if r['mode']==mode]
  dest=p/f'{name}_{mode}_summary.json';dest.write_text(json.dumps(z,separators=(',',':')))
  print(dest.name,dest.stat().st_size,hashlib.sha256(dest.read_bytes()).hexdigest())
 if name=='intervention':
  by={(r['seed'],r['rep'],r['mode']):r for r in rows}
  for m in ('native','target','control'):
   z=[r for r in rows if r['mode']==m]
   print(m,'initial/final',*[sum(r['trace'][i]['target'] for r in z) for i in (0,-1)],'mean',statistics.mean(x['target'] for r in z for x in r['trace'][1:]),'target_use',sum(r['flows'].get('target_use',0) for r in z),'blocked',sum(r['flows'].get('blocked',0) for r in z))
  for m in ('native','control'):
   ds=[statistics.mean(x['target'] for x in by[s,k,'target']['trace'][1:])-statistics.mean(x['target'] for x in by[s,k,m]['trace'][1:]) for s in range(28001,28013) for k in range(2)]
   print('target minus',m,'mean',statistics.mean(ds),'lower',sum(x<0 for x in ds),'equal',sum(x==0 for x in ds))
for n in ('templates/28008_native/state.json','templates/28008_native/relations.json','templates/28003_native/state.json'):
 f=p/n;print(n,f.stat().st_size,hashlib.sha256(f.read_bytes()).hexdigest())
