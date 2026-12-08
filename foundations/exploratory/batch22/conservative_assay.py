import sys,pathlib
sys.path.insert(0,'/mnt/c/Users/rino/yuan-foundations/batch21')
from functional import *
BASE=ROOT/'batch22'/'internal'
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
def run_assay():
 test=execute([(translate('((SK)K)'),num(n)) for n in inputs],'ski_smoke')
 assert test==[num(n) for n in inputs],test
 paths=sorted(p for p in BASE.iterdir() if p.is_dir())
 libs={p.name:set(json.loads((p/'library.json').read_text())) for p in paths}
 terms=sorted({s for lib in libs.values() for s in lib if mass(s)<=12})
 print('selected terms',len(terms),'from',len(set.union(*libs.values())),flush=True)
 encoded=[translate(s) for s in terms]
 with concurrent.futures.ThreadPoolExecutor(max_workers=18) as ex:rows=[r for chunk in ex.map(assay,[(i,encoded[i:i+64]) for i in range(0,len(encoded),64)]) for r in chunk]
 for r in rows:r['class']=classify(r['numeric'])
 v=verify(rows,encoded)
 # canonical lambda syntax strings may share semantic mappings.
 good={s:v[ident(e)] for s,e in zip(terms,encoded) if ident(e) in v}
 result=[]
 for p in paths:
  initial=libs[p.name];final={x for c in json.loads((p/'state.json').read_text())['cells'] for x in c}
  maps=lambda ss:sorted({tuple(good[x]['poly']) for x in ss&good.keys()})
  result.append(dict(path=p.name,eligible=sum(mass(x)<=12 for x in initial),generated=maps(initial),final=maps(final),final_terms=sorted(final&good.keys())))
 (BASE/'functional.json').write_text(json.dumps(dict(terms=len(terms),applications=len(terms)*len(inputs),verified=good,results=result),separators=(',',':')))
 print('verified terms',len(good),'maps',len({tuple(x['poly']) for x in good.values()}),flush=True)
 for mode in ('local','global','inert'):
  for q in (.25,.42):
   z=[r for r in result if r['path'].endswith(f'_{mode}_{q}')]
   print(mode,q,'generated worlds',sum(bool(x['generated']) for x in z),'generated maps',sum(len(x['generated']) for x in z),'final worlds',sum(bool(x['final']) for x in z),flush=True)
if __name__=='__main__':run_assay()
