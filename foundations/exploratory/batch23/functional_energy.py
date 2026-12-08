import sys
sys.path.insert(0,'/mnt/c/Users/rino/yuan-foundations/batch21')
from functional import *
BASE=ROOT/'batch23'/'energy'
def translate(s):
 def read(i):
  c=s[i]
  if c=='S':return r'\x.\y.\z.((x)z)(y)z',i+1
  if c=='K':return r'\x.\y.x',i+1
  if c=='I':return r'\x.x',i+1
  assert c=='('
  a,j=read(i+1);b,j=read(j);assert s[j]==')'
  return '('+a+')'+b,j+1
 v,n=read(0);assert n==len(s);return v
def mass(s):return len(s)-2*s.count('(')
if __name__=='__main__':
 import random
 paths=sorted(x for x in BASE.glob('29*_*_*') if x.is_dir());assert len(paths)==72
 libs={};final={};all_terms=set()
 for p in paths:
  lib=json.loads((p/'library.json').read_text());groups=collections.defaultdict(list)
  for s in lib['all']:
   if mass(s)<=12:groups[mass(s)].append(s)
  rng=random.Random(int(p.name[:5]))
  sample=set(s for v in groups.values() for s in rng.sample(sorted(v),min(len(v),150)))
  final[p.name]={s for c in json.loads((p/'state.json').read_text())['cells'] for s in c if mass(s)<=12}
  libs[p.name]=(sample,set(lib['first']),len(lib['all']))
  all_terms.update(sample|final[p.name])
 terms=sorted(all_terms);encoded=[translate(s) for s in terms]
 assert execute([(translate('((SK)K)'),num(n)) for n in inputs],'b23ski')==[num(n) for n in inputs]
 print('terms',len(terms),flush=True)
 with concurrent.futures.ThreadPoolExecutor(max_workers=20) as ex:rows=[r for chunk in ex.map(assay,[(i,encoded[i:i+64]) for i in range(0,len(encoded),64)]) for r in chunk]
 for r in rows:r['class']=classify(r['numeric'])
 v=verify(rows,encoded);good={s:v[ident(e)] for s,e in zip(terms,encoded) if ident(e) in v}
 out=[]
 for p in paths:
  sample,first,total=libs[p.name]
  maps=lambda ss:sorted({tuple(good[x]['poly']) for x in ss&good.keys()})
  out.append(dict(path=p.name,sampled=len(sample),total_eligible=total,generated=maps(sample),reaction_first=maps(sample&first),final=maps(final[p.name]),final_terms=sorted(final[p.name]&good.keys())))
 (BASE/'functional.json').write_text(json.dumps(dict(terms=len(terms),applications=len(terms)*len(inputs),verified=good,results=out),separators=(',',':')))
 print('applications',len(terms)*len(inputs),'verified',len(good),'maps',len({tuple(x['poly']) for x in good.values()}),flush=True)

 for mode in ('reversible','hybrid'):
  for protocol in ('closed','uniform','gradient'):
   z=[r for r in out if r['path'].endswith('_'+protocol+'_'+mode)]
   print(mode,protocol,'generated',sum(bool(r['generated']) for r in z),'first_reaction',sum(bool(r['reaction_first']) for r in z),'final',sum(bool(r['final']) for r in z),'final maps',sum(len(r['final']) for r in z),flush=True)
