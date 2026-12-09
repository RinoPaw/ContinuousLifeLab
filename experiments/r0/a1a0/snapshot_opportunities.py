import pathlib,struct,csv,json,hashlib
import sys
p=pathlib.Path(sys.argv[1])
def ev(r,i):return (r>>(3*i))&7
def comp(a,b):return sum(ev(a,ev(b,i))<<(3*i) for i in range(8))
def inv(a):return sum(i<<(3*ev(a,i)) for i in range(8))
rows=[]
for mode in (2,3):
 for d in csv.DictReader((p/f'40597_L32_m{mode}.csv').open(encoding='utf-8-sig')):
  t,arm,seed=map(int,(d['t'],d['arm'],d['seed']))
  if arm not in (0,1):continue
  f=p/f'dyn_32_16_{seed}_{mode}_4_{arm}_{t}.bin'
  raw=f.read_bytes()
  x=list(struct.iter_unpack('<10iI',raw))
  assert len(x)==1024
  mass=[0]*4;pop=[0]*16;en=0
  for g,e,*v in x:
   assert 0<=e<=4 and min(v[:8])>=0
   en+=e+sum(v[4:8])
   for k in range(4):mass[k]+=v[k]+v[k+4]
   if g>=0:
    assert sorted(ev(v[8],i) for i in range(8))==list(range(8))
    pop[g]+=1;mass[g//4]+=1;mass[g%4]+=1
   else:assert v[8]==4294967295
  assert mass==[int(d[f'mass{i}']) for i in range(4)] and pop==[int(d[f'p{i}']) for i in range(16)]
  assert en==int(d['energy']) and en+int(d['heat'])==int(d['e0'])+int(d['feed'])
  types={(s[0],s[10]) for s in x if s[0]>=0}
  eligible=novel=0;products=set();new=set()
  def nb(i,di):
   return ((i//32+(di==0)-(di==1))%32)*32+(i%32+(di==2)-(di==3))%32
  for i,s in enumerate(x):
   if s[0]<0:continue
   r=s[10]
   for di in range(4):
    q=x[nb(i,di)];partner=x[nb(i,di^1)][10]
    if q[0]>=0:continue
    for ch in (0,1):
     a=ev(r,1 if ch else 3)&3;b=ev(r,2 if ch else 4)&3
     if not(q[6+a] and q[2+b]):continue
     nr=r
     if partner!=4294967295:nr=(comp(r,partner) if ch else comp(partner,r)) if mode==2 else comp(r,comp(partner,inv(r)))
     z=(4*a+b,nr);eligible+=1;products.add(z)
     if z not in types:novel+=1;new.add(z)
  rows.append(dict(mode=mode,seed=seed,t=t,arm=arm,types=len(types),eligible=eligible,novel=novel,products=len(products),new_types=len(new),sha256=hashlib.sha256(raw).hexdigest()))
print(json.dumps(rows,separators=(',',':')))
