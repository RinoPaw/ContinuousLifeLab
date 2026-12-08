from graph import *
import statistics,hashlib
def loadrows(p):
 return [r for f in sorted(p.glob('results*.json')) for r in json.loads(f.read_text())]
for path,modes in [(ROOT,('fixed','match','anti','neutral')),(ROOT/'replicate',('match','anti','neutral','blind')),(ROOT/'control',('data','control','both','blind'))]:
 rows=loadrows(path);assert len(rows)==64
 print(path.name)
 for m in modes:
  z=[r for r in rows if r['mode']==m];assert len(z)==16
  if path==ROOT:print(m,'early/late positive',sum(r['early_score']>.005 for r in z),sum(r['late_score']>.005 for r in z),'profile difference',statistics.mean(sum(r['profile_difference'])/2 for r in z))
  else:
   keys=('early','late','graph') if path.name=='replicate' else ('known','novel')
   print(m,[(k,statistics.mean(r[k]['accuracy'] for r in z),statistics.mean(r[k]['between']-r[k]['within'] for r in z)) for k in keys])
   if path.name=='control':
    print('port differences/effects',[(statistics.mean(w['interventions'][i]['changed'] for r in z for w in r['interventions']),statistics.mean(w['interventions'][i]['effect'] for r in z for w in r['interventions'])) for i in range(3)])
  (ROOT/f'{path.name}_{m}_summary.json').write_text(json.dumps(z,separators=(',',':')))
 if path.name=='control':
  top=sorted((r for r in rows if r['mode']!='blind'),key=lambda r:(r['novel']['accuracy']+r['known']['accuracy'],r['novel']['between']-r['novel']['within']),reverse=True)[:4]
  print('top',[(r['seed'],r['mode'],r['known'],r['novel']) for r in top])
  (ROOT/'candidate_list.json').write_text(json.dumps([(r['seed'],r['mode']) for r in top]))
