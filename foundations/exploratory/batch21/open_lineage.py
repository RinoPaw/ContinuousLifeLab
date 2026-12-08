from functional import *
p=BASE/'open_24010_slow'
data=json.loads((BASE/'open_assay.json').read_text())
verified=data['verified'];active=list(map(ident,load(p/'world0')));res=list(map(ident,load(p/'world0.residue')))
initial=set(active+res);seen=set(initial);feed=set(map(ident,(p/'feed').read_text().splitlines()))
old={x for x in initial if x in verified};ancestry=set(old);records=[];t=-1
for l in (p/'events.log').open():
 l=l.rstrip('\n')
 if l.startswith(('EVENT: ','MISS: ','FEED: ')):
  t=int(l.split()[1])
  if t>=12000:break
  if l.startswith('EVENT: '):_,a,b,v,ok,ext=map(int,l.split()[1:])
  elif l.startswith('FEED: '):
   _,_,q,s=l.split(' ',3);res[int(q)]=ident(s);seen.add(ident(s))
 elif t>=0 and l.startswith('OP1: '):ax=ident(l[5:]);assert ax==active[a]
 elif t>=0 and l.startswith('OP2: '):bx=ident(l[5:]);assert bx==(res[b] if ext else active[b])
 elif t>=0 and l.startswith('ADD: '):
  prod=ident(l[5:]);fresh=prod not in seen
  if fresh and {ax,bx}&ancestry:ancestry.add(prod)
  if prod in verified and (fresh or prod not in active):
   records.append(dict(t=t,product=prod,map=verified[prod]['poly'],a=ax,b=bx,parents_maps=[verified[x]['poly'] for x in (ax,bx) if x in verified],fresh=fresh,direct_old=bool({ax,bx}&old),first_birth_ancestry=prod in ancestry))
  seen.add(prod)
 elif t>=0 and l.startswith('RES: '):
  _,i,s=l.split(' ',2);i=int(i);assert ident(s)==active[v];res[i]=active[v];active[v]=prod
assert active==list(map(ident,load(p/'world6'))) and res==list(map(ident,load(p/'world6.residue')))
out=dict(records=records,old_ids=sorted(old),final=[dict(id=x,poly=verified[x]['poly'],active=active.count(x),residue=res.count(x),first_birth_ancestry=x in ancestry) for x in sorted(set(active+res)&verified.keys())])
(BASE/'open_lineage.json').write_text(json.dumps(out,separators=(',',':')))
print('final',out['final'])
print('new functional records',[r for r in records if r['fresh']])
