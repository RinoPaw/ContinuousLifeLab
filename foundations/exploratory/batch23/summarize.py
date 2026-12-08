import pathlib,json,hashlib,statistics
p=pathlib.Path.home()/'yuan-foundations'/'batch23'
for name in ('extract','continuation','reversible','long','energy'):
 files=sorted((p/name).glob('results*.json'))
 rows=[r for f in files for r in json.loads(f.read_text())]
 print(name,len(rows),sum(r['steps'] for r in rows),flush=True)
 groups={}
 for r in rows:
  k=(r['mode'],r.get('start',''),r.get('protocol',''));groups.setdefault(k,[]).append(r)
 for k,z in groups.items():
  flow={a:sum(r['flows'].get(a,0) for r in z) for a in ('S','K','I','revS','revI','revK','internal_donor','S_attempt')}
  print(k,len(z),flow,'complex',round(statistics.mean(r['trace'][-1]['complex_mass'] for r in z),5))
  if name in ('extract','continuation'):
   print('born/reuse/final',*[sum(r[k] for r in z) for k in ('first_reaction','later_reaction_reuse','first_reaction_final')])
  if name=='continuation':
   print('changed',sum(r['changes'] for r in z),'repeat',sum(sum(r['repeats']) for r in z)/max(1,sum(sum(r['repeat_denominators']) for r in z)))
  if name in ('reversible','long','energy'):
   print('first/last activity',*[sum(r['windows'][i]['events'] for r in z) for i in (0,-1)],'new final',sum(r['present'] for r in z))
  if name=='long':
   print('inverse',sum(r['windows'][-1]['inverse'] for r in z)/sum(r['windows'][-1]['events'] for r in z))
  if name=='energy':
   print('mean bonds',statistics.mean(sum(r['trace'][-1]['half_bonds']) for r in z),'mean free',statistics.mean(r['trace'][-1]['energy'] for r in z),'half activity',[sum(r['trace'][-1]['half_activity'][i] for r in z) for i in (0,1)])
  key='_'.join(x for x in k if x);dest=p/f'{name}_{key}_summary.json'
  # Keep per-run counts and initial/final observations; long intermediate checkpoints remain local.
  compact=[]
  for r in z:
   rr={x:v for x,v in r.items() if x not in ('trace','windows')};rr['initial']=r['trace'][0];rr['final']=r['trace'][-1]
   if 'windows'in r:rr['first_window']=r['windows'][0];rr['last_window']=r['windows'][-1]
   compact.append(rr)
  dest.write_text(json.dumps(compact,separators=(',',':')))
 for f in files:print(f.relative_to(p),hashlib.sha256(f.read_bytes()).hexdigest(),f.stat().st_size)
for name in ('reversible','energy'):
 f=p/name/'functional.json';r=json.loads(f.read_text())
 print(name,'assay',r['applications'],'maps',sorted({tuple(v['poly']) for v in r['verified'].values()}),'final',[x for x in r['results'] if x['final']])
 print(f.relative_to(p),hashlib.sha256(f.read_bytes()).hexdigest(),f.stat().st_size)
