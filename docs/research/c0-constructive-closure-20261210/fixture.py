"""Exact native C0 three-rule closure and finite spatial repair support."""
import itertools,json,sys
from pathlib import Path
import numpy as np
def pack(a):
 return (a.astype(np.int64)*(1<<(3*np.arange(8)))).sum(axis=-1)
def dec(a):
 return [(int(a)>>(3*i))&7 for i in range(8)]
def ev(a,i):return (a>>(3*i))&7
def comp(a,b):
 r=np.zeros(np.broadcast_shapes(np.shape(a),np.shape(b)),dtype=np.int64)
 for i in range(8):r|=ev(a,ev(b,i))<<(3*i)
 return r
def all3(m):return ((m&3)>0)&((m&12)>0)&((m&48)>0)
perms=np.array(list(itertools.permutations(range(8))),dtype=np.int64)
identity=pack(np.arange(8))
assert len(perms)==40320
inv=pack(perms[np.all(np.take_along_axis(perms,perms,axis=1)==np.arange(8),axis=1)])
inv=inv[inv!=identity]
i,j=np.triu_indices(len(inv),1)
a,b=inv[i],inv[j];r=comp(a,b)
assert np.all((r!=a)&(r!=b)&(r!=identity))
tri=np.unique(np.sort(np.stack([a,b,r],axis=1),axis=1),axis=0)
alg=np.zeros(len(tri),dtype=np.int64);par=alg.copy();cross=alg.copy()
for t in range(3):
 others=[k for k in range(3) if k!=t]
 for o in range(2):
  A=tri[:,others[o]];B=tri[:,others[1-o]];T=tri[:,t]
  m=1<<(2*t+o)
  for choice in (0,1):
   z=4*(ev(A,1 if choice else 3)&3)+(ev(A,2 if choice else 4)&3)
   ok=(comp(A,B) if choice else comp(B,A))==T
   p=ok&((z//4==(ev(A,0)&3))|(z//4==(ev(B,0)&3)))
   c=ok&(z//4==(ev(B,0)&3))
   alg|=ok.astype(np.int64)*m;par|=p.astype(np.int64)*m;cross|=c.astype(np.int64)*m
assert np.all(all3(alg)) and np.all((cross&par)==cross) and np.all((par&alg)==par)
masks=sorted(set(map(int,cross[all3(cross)])))
def describe(t):
 out=[]
 for target in range(3):
  rest=[i for i in range(3) if i!=target]
  for actor,partner in [rest,rest[::-1]]:
   A,B,T=map(int,[t[actor],t[partner],t[target]])
   for choice in (0,1):
    R=int(comp(A,B) if choice else comp(B,A))
    z=4*(ev(A,1 if choice else 3)&3)+(ev(A,2 if choice else 4)&3)
    if R==T and z//4==(ev(B,0)&3):
     out.append(dict(child=target+1,actor=actor+1,partner=partner+1,choice=choice,species=z,activated=z//4))
 return out
witness={}
for m in masks:
 q=tri[np.flatnonzero(cross==m)[0]]
 witness[str(m)]=dict(rules=[dec(x) for x in q],channels=describe(q),triads=int((cross==m).sum()))
# Exhaustive patch enumeration. Classes 1..3; empty 0. Surrounding lattice vacant.
def neighbors(i):
 y,x=divmod(i,3)
 return [3*yy+xx for yy,xx in [(y-1,x),(y+1,x),(y,x-1),(y,x+1)] if 0<=yy<3 and 0<=xx<3]
def connected(m):
 if not m:return False
 q=[(m&-m).bit_length()-1];seen=1<<q[0]
 for k in q:
  for j in neighbors(k):
   if m&(1<<j) and not seen&(1<<j):seen|=1<<j;q.append(j)
 return seen==m
c=((np.arange(4**9,dtype=np.int64)[:,None]>>(2*np.arange(9)))&3).astype(np.int8)
occ=(c>0)
bits=(occ*(1<<np.arange(9))).sum(axis=1)
valid=np.array([connected(k) for k in range(512)])[bits]
for t in (1,2,3):valid&=np.any(c==t,axis=1)
c=c[valid];n=(c>0).sum(axis=1)
pairs=[]
for i in range(9):
 y,x=divmod(i,3)
 for j in neighbors(i):
  yy,xx=divmod(j,3);ty,tx=2*y-yy,2*x-xx
  target=3*ty+tx if 0<=ty<3 and 0<=tx<3 else -1
  pairs.append((i,j,target))
assert len(pairs)==24
good=np.ones((len(masks),len(c)),bool);alls=good.copy();same=good.copy()
for k in range(9):
 present=c[:,k]>0
 v=np.zeros(len(c),dtype=np.int64);s=v.copy()
 for a,b,t in pairs:
  if k in (a,b):continue
  ca,cb=c[:,a],c[:,b]
  ok=(ca>0)&(cb>0)&(ca!=cb)
  if t>=0 and t!=k:ok&=c[:,t]==0
  child=6-ca[ok]-cb[ok]
  flag=1<<(2*(child.astype(np.int64)-1)+(ca[ok]>cb[ok]).astype(np.int64))
  v[ok]|=flag
  if t==k:s[ok]|=flag
 shift=2*(np.maximum(c[:,k],1).astype(np.int64)-1)
 for j,m in enumerate(masks):
  good[j]&=~present|((((v&m)>>shift)&3)>0)
  alls[j]&=~present|all3(v&m)
  same[j]&=~present|((((s&m)>>shift)&3)>0)
assert not np.any(good[:,n==3])
assert np.all(~alls|good) and np.all(~same|good)
def stat(q):
 hist={str(k):int((q&(n==k)).sum()) for k in range(3,10)}
 if not q.any():return dict(hist=hist,min=None,count=0,witness=None)
 k=int(n[q].min());sel=q&(n==k);z=c[np.flatnonzero(sel)[0]]
 return dict(hist=hist,min=k,count=int(sel.sum()),witness=z.reshape(3,3).tolist())
spatial={str(m):dict(repair_anywhere=stat(good[j]),all_three=stat(alls[j]),repair_same_site=stat(same[j])) for j,m in enumerate(masks)}
result=dict(involutions=len(inv),pairs=int(len(inv)*(len(inv)-1)//2),triples=len(tri),algebraic_all=int(all3(alg).sum()),parent_supported_all=int(all3(par).sum()),cross_supported_all=int(all3(cross).sum()),masks=witness,connected_configurations=len(c),configurations_by_count={str(k):int((n==k).sum()) for k in range(3,10)},spatial=spatial)
out=Path(sys.argv[1])
with out.open("x",encoding="utf-8") as f:json.dump(result,f,indent=2);f.write("\n")
print(json.dumps(result,separators=(",",":")))
