import sys,pathlib
sys.path.insert(0,str(pathlib.Path('/mnt/c/Users/rino/yuan-foundations/batch20')))
from assay import *
from fractions import Fraction
BASE=ROOT/'batch21'
def verify(rows,terms):
 hold=(5,7,8,10,12,13)
 known2={num(i):i for i in range(513)}
 cand=[]
 for r,s in zip(rows,terms):
  if r['class'] in ('incomplete','constant','identity'):continue
  v=r['numeric'];a=Fraction(v[2]-2*v[1]+v[0],2);b=Fraction(v[1]-v[0])-a;c=Fraction(v[0])
  if all(a*n*n+b*n+c==x for n,x in zip(inputs,v)):cand.append((r,s,(a,b,c)))
 out=execute([(s,num(n)) for r,s,f in cand for n in hold],'holdout')
 result={}
 for i,(r,s,f) in enumerate(cand):
  val=[known2.get(x) for x in out[i*len(hold):(i+1)*len(hold)]]
  if val==[f[0]*n*n+f[1]*n+f[2] for n in hold]:
   result[r['id']]=dict(term=s,poly=list(map(str,f)),holdout=val)
 return result
def analyze(mode):
 paths=sorted(BASE.glob(f'world_*_{mode}'));assert len(paths)==12
 mats=set(load(paths[0]/'world0'))
 terms=sorted(mats|{s for p in paths for s in json.loads((p/'products.json').read_text())})
 t=time.monotonic()
 with concurrent.futures.ThreadPoolExecutor(max_workers=18) as ex:rows=[r for chunk in ex.map(assay,[(i,terms[i:i+64]) for i in range(0,len(terms),64)]) for r in chunk]
 for r in rows:r['class']=classify(r['numeric'])
 verified=verify(rows,terms)
 before={tuple(x['poly']) for x in verified.values() if x['term'] in mats}
 novel={i:x for i,x in verified.items() if tuple(x['poly']) not in before}
 result=[]
 for p in paths:
  new=set(map(ident,json.loads((p/'products.json').read_text())))
  hist=[set(map(ident,load(p/f'world{k}')))|set(map(ident,load(p/f'world{k}.residue'))) for k in range(7)]
  active=set(map(ident,load(p/'world6')))
  res=set(map(ident,load(p/'world6.residue')))
  maps=lambda ids:sorted({tuple(novel[x]['poly']) for x in ids&novel.keys()})
  result.append(dict(path=p.name,terms=len(new),novel_types=len(new&novel.keys()),novel_maps=maps(new),final_active=maps(active),final_residue=maps(res),trace=[len(maps(x)) for x in hist],final_ids=sorted((active|res)&novel.keys())))
 (BASE/f'assay_{mode}.json').write_text(json.dumps(dict(mode=mode,terms=len(terms),applications=len(terms)*len(inputs),verified=novel,results=result),separators=(',',':')))
 print(mode,'terms',len(terms),'apps',len(terms)*len(inputs),'new_maps',len({tuple(x['poly']) for x in novel.values()}),'born',sum(len(x['novel_maps']) for x in result),'final worlds',sum(bool(x['final_ids']) for x in result),'final active',sum(len(x['final_active']) for x in result),'final residue',sum(len(x['final_residue']) for x in result),'sec',time.monotonic()-t,flush=True)
if __name__=='__main__':
 for mode in sys.argv[1:]:analyze(mode)
