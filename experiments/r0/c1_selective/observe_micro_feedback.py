"""Activation-to-new-carrier-to-contact descriptive observer."""
import csv,json,sys
from pathlib import Path
import numpy as np
N=1024;L=32;H=128*N
root=Path(sys.argv[1]);out=Path(sys.argv[2])
site=np.arange(N);grid=site.reshape(L,L)
nb=np.stack([np.roll(grid,-1,0),np.roll(grid,1,0),np.roll(grid,-1,1),np.roll(grid,1,1)],axis=-1).reshape(N,4)
edge=np.stack([2*site,2*nb[:,1],2*site+1,2*nb[:,3]+1],axis=1)
assert np.array_equal(edge,edge[nb,np.arange(4)^1])
tile=(site//L//8)*4+site%L//8
def read(d,f,w):return np.fromfile(d/f,dtype='<u8').reshape(-1,w).astype(np.int64)
def scan(d):
 h=read(d,'lineage.bin',8);e=read(d,'contacts.bin',8);ev=read(d,'events.bin',8);flux=read(d,'flux.bin',10)
 assert all(np.all(np.diff(z[:,0])>=0) for z in [h,e,ev,flux])
 births={int(r[2]):r for r in h if r[1]==1}
 used={int(r[1]):r for r in flux};assert len(used)==len(flux)
 first={}
 for t,why,i,z,a,b,m,count in e:
  if why==0:
   for k in (a,b):first.setdefault(int(k),int(t))
 paths=list(csv.DictReader((d/'run.csv').open()))
 def snap(r):
  name='history_'+'_'.join(r[k] for k in ['L','chem','seed','mode','rate','arm','t'])
  return np.fromfile(d/(name+'.bin'),dtype='<i4').reshape(N,11)
 stock=snap(paths[0])[:,6:10].astype(np.int64).copy();initial=stock.copy()
 occ=np.zeros(N,dtype=np.int64);bond=np.zeros(2*N,dtype=bool);eh=hh=0
 data=[];seen=set()
 for t,kind,i,j,k,id,g,rule in ev:
  if kind==0:
   assert t not in seen;seen.add(int(t))
   if t in used:
    r=used[t];child=births[int(r[6])]
    assert r[2]==id and r[3]==g and r[4]==rule and r[5]==i and r[7]//4==k and r[0]>=t
    assert child[0]==r[0] and child[3]==r[9] and child[6]==r[7] and child[7]==r[8]
   if 16*N<=t<48*N:
    while hh<len(h) and h[hh,0]<=t:
     _,kindh,id0,site0,*_=h[hh]
     if kindh==2:
      assert occ[site0]==id0;occ[site0]=0
     else:
      assert occ[site0]==0;occ[site0]=id0
     hh+=1
    while eh<len(e) and (e[eh,0]<t or (e[eh,0]==t and e[eh,1]==2)):
     _,why,a,z,*_=e[eh];ed=edge[a,z]
     assert bond[ed]!=(why==0);bond[ed]=why==0;eh+=1
    assert occ[i]==id
    assert np.all(~bond[edge[i]]|(occ[nb[i]]>0))
    assert np.all(~bond[edge[j]]|(occ[nb[j]]>0))
    deg=int(bond[edge[i]].sum());degj=int(bond[edge[j]].sum())
    n=int((occ[nb[i]]>0).sum())
    z=used.get(int(t));consumed=z is not None and z[0]<t+64*N
    local=bool(consumed and tile[j]==tile[z[9]])
    joined=bool(consumed and int(z[6]) in first and z[0]<=first[int(z[6])]<z[0]+16*N)
    data.append([deg>0,degj>0,int(t//(16*N)),int(k),n,int(occ[j]>0),min(int(stock[j,k]),2),int(consumed),int(local),int(joined)])
   stock[j,k]+=1
  elif kind==1:
   stock[i,k]-=1;stock[j,k]+=1
  elif kind==2:stock[i,k]-=1
  elif kind==3:stock[j,k]-=1
  else:raise ValueError(kind)
  assert stock[i].min()>=0 and stock[j].min()>=0
 assert set(used)<=seen and np.array_equal(stock,snap(paths[-1])[:,6:10])
 a=np.array(data,dtype=np.int64)
 assert len(a)>0
 def stats(exposure):
  x=a[:,exposure].astype(bool);y=a[:,7:10]
  def group(mask):
   n=int(mask.sum());v=y[mask].sum(0)
   return dict(n=n,consumed=int(v[0]),local=int(v[1]),joined=int(v[2]))
  _,inv=np.unique(a[:,2:7],axis=0,return_inverse=True)
  w=0.;diff=np.zeros(3);overlap=0;strata=0
  for j in range(int(inv.max())+1):
   m=inv==j;n1=int((m&x).sum());n0=int((m&~x).sum())
   if n1 and n0:
    weight=n1*n0/(n1+n0);diff+=weight*(y[m&x].mean(0)-y[m&~x].mean(0));w+=weight;overlap+=n1+n0;strata+=1
  return dict(exposed=group(x),unexposed=group(~x),overlap=overlap,strata=strata,weight=w,rd=(diff/w).tolist() if w else None)
 return dict(run=d.name,all_activations=len(seen),all_consumed=len(flux),cohort=len(a),initial_active=int(initial.sum()),final_active=int(stock.sum()),actor=stats(0),receiver=stats(1))
rows=[scan(d) for d in sorted((root/'runs').iterdir()) if d.is_dir()]
assert len(rows)==25
out.mkdir(exist_ok=False)
(out/'results.json').write_text(json.dumps(rows,indent=2)+'\n')
print(json.dumps(rows,separators=(',',':')))
