import pathlib,json,collections,hashlib
p=pathlib.Path.home()/'yuan-foundations'/'batch22'
f=json.loads((p/'internal/functional.json').read_text())
print('maps',collections.Counter(tuple(v['poly']) for v in f['verified'].values()))
print('final',[r for r in f['results'] if r['final']])
for m in ('conservative','internal'):
 r=json.loads((p/m/'results.json').read_text())
 for mode in ('local','global','inert'):
  for ratio in (.25,.42):
   z=[x for x in r if (x['mode'],x['ratio'])==(mode,ratio)]
   print(m,mode,ratio,'final complex mean',round(sum(x['trace'][-1]['complex_mass'] for x in z)/len(z),4),'ready',round(sum(x['trace'][-1]['reduction_ready'] for x in z)/len(z),2),'regen final',sum(x['regens_final'] for x in z))
for n in ('assay.json','results24001.json','results24005.json','conservative/results.json','internal/results.json','internal/functional.json'):
 b=(p/n).read_bytes();print(n,len(b),hashlib.sha256(b).hexdigest())
