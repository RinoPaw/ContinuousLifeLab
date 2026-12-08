from assay import *
from fractions import Fraction
def fit(vals):
 a=Fraction(vals[2]-2*vals[1]+vals[0],2);b=Fraction(vals[1]-vals[0])-a;c=Fraction(vals[0])
 return (a,b,c) if all(a*n*n+b*n+c==v for n,v in zip(inputs,vals)) else None
if __name__=='__main__':
 records=json.loads((BASE/'small_assay_terms.json').read_text());known2={num(i):i for i in range(513)}
 hold=(5,7,8,10,12,13)
 pairs=[(r['term'],num(n)) for r in records for n in hold]
 outputs=execute(pairs,'heldout')
 verified={}
 for k,r in enumerate(records):
  f=fit(r['numeric'])
  vals=[known2.get(x) for x in outputs[k*len(hold):(k+1)*len(hold)]]
  if f is not None and vals==[f[0]*n*n+f[1]*n+f[2] for n in hold]:
   r['poly']=[str(x) for x in f];r['holdout']=vals;verified[r['id']]=r
 print('verified polynomial terms',len(verified),'maps',len({tuple(r['poly']) for r in verified.values()}))
 baseline={tuple(verified[x]['poly']) for x in verified if verified[x]['term'] in json.loads((BASE/'materials.json').read_text())}
 novel={x:r for x,r in verified.items() if tuple(r['poly']) not in baseline}
 print('novel maps',sorted({tuple(r['poly']) for r in novel.values()}))
 rows=[]
 for p in sorted(BASE.glob('small_220*_*')):
  active=[ident(x) for x in load(p/'world0')];res=[];seen=set(active);born={};child=[];deaths=collections.Counter();regen=collections.Counter();t=-1
  products=collections.Counter()
  for l in (p/'events.log').open():
   l=l.rstrip('\n')
   if l.startswith(('EVENT: ','MISS: ')):
    t=int(l.split()[1])
    if t>=6000:break
    if l.startswith('EVENT: '):_,a,b,v,ok,ext=map(int,l.split()[1:])
   elif t>=0 and l.startswith('OP1: '):ax=ident(l[5:]);assert ax==active[a]
   elif t>=0 and l.startswith('OP2: '):bx=ident(l[5:]);assert bx==(res[b] if ext else active[b])
   elif t>=0 and l.startswith('ADD: '):
    prod=ident(l[5:])
    if prod in novel:
     products[prod]+=1
     if prod not in seen:born[prod]=dict(t=t,a=ax,b=bx,ext=ext)
     elif prod not in active:regen[prod]+=1
    if prod in novel and prod not in seen and ({ax,bx}&born.keys()):
     # Check first occurrence strictly after parent birth, not merely itself.
     if any(x in born and born[x]['t']<t for x in (ax,bx)):
      child.append(dict(t=t,product=prod,a=ax,b=bx))
    seen.add(prod)
   elif t>=0 and l.startswith('RES: '):
    _,i,s=l.split(' ',2);i=int(i);old=ident(s);assert old==active[v]
    if i==len(res):res.append(old)
    else:res[i]=old
    active[v]=prod
    if old in novel and old not in active:deaths[old]+=1
  assert active==[ident(x) for x in load(p/'world6')] and res==[ident(x) for x in load(p/'world6.residue')]
  rows.append(dict(path=p.name,born=born,child=child,regen=dict(regen),final={x:active.count(x) for x in set(active)&novel.keys()},residue={x:res.count(x) for x in set(res)&novel.keys()},trace=[dict(t=k*1000,functions=len({tuple(novel[ident(s)]['poly']) for s in load(p/f'world{k}') if ident(s) in novel})) for k in range(7)]))
 (BASE/'verified_terms.json').write_text(json.dumps(list(verified.values()),separators=(',',':')))
 (BASE/'lineage.json').write_text(json.dumps(rows,separators=(',',':')))
 for m in ('local','closed'):
  z=[r for r in rows if r['path'].endswith('_'+m)]
  print(m,'born',sum(len(r['born']) for r in z),'child',sum(len(r['child']) for r in z),'regeneration',sum(sum(r['regen'].values()) for r in z),'final',sum(len(r['final']) for r in z),'residue',sum(len(r['residue']) for r in z))
 print('candidate',[(r['path'],[(novel[x]['poly'],v,r['born'][x]['t']) for x,v in r['final'].items()],r['trace']) for r in rows if r['final']])
 print('example child',[(r['path'],[(novel[x['product']]['poly'],[novel[y]['poly'] for y in (x['a'],x['b']) if y in novel],x['t']) for x in r['child'][:4]]) for r in rows if r['child']][:3])
