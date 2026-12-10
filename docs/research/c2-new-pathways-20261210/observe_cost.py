"""Read-only local channel availability on frozen C2-L states."""
import csv,json,sys
from pathlib import Path
import numpy as np
root=Path(sys.argv[1]);out=Path(sys.argv[2]);L=32;N=L*L
site=np.arange(N);grid=site.reshape(L,L)
nb=np.stack([np.roll(grid,-1,0),np.roll(grid,1,0),np.roll(grid,-1,1),np.roll(grid,1,1)],axis=-1).reshape(N,4)
def read(d,f,w):return np.fromfile(d/f,dtype='<u8').reshape(-1,w).astype(np.int64)
def ev(p,i):return (int(p)>>(3*i))&7
def comp(p,q):return sum(ev(p,ev(q,i))<<(3*i) for i in range(8))
def products(p):return [{ev(p,0)&3},{4*(ev(p,1)&3)+(ev(p,2)&3),4*(ev(p,3)&3)+(ev(p,4)&3)}]
def metrics(p,q,available):
 a,b,c=map(products,[p,q,comp(p,q)])
 reverse=products(comp(q,p))
 result=[]
 for k in range(2):
  aa,bb,cc,rr,v=a[k],b[k],c[k],reverse[k],available[k]
  result.append(dict(native=len(aa&v),relay_added=len((bb-aa)&v),compound_added=len((cc-aa)&v),strict=len(cc-aa-bb),strict_eligible=len((cc-aa-bb)&v),lost_substitution=len((aa-cc)&v),union=len((aa|cc)&v),reverse_strict_eligible=len((rr-aa-bb)&v),native_blocked_compound_available=int(not (aa&v) and bool(cc&v)),both_blocked_compound_available=int(not ((aa|bb)&v) and bool(cc&v))))
 return result
def add(dst,src):
 for k,v in src.items():dst[k]=dst.get(k,0)+int(v)
def scan(d,t):
 h=read(d,'lineage.bin',8);e=read(d,'joins.bin',8)
 b=h[(h[:,1]!=2)&(h[:,0]<t*N)];dead=h[(h[:,1]==2)&(h[:,0]<t*N),2];b=b[~np.isin(b[:,2],dead)]
 assert len(np.unique(b[:,3]))==len(b)
 ids=np.zeros(N,dtype=np.int64);rules=np.full(N,0xffffffff,dtype=np.int64)
 ids[b[:,3]]=b[:,2];rules[b[:,3]]=b[:,7]
 r=next(x for x in csv.DictReader((d/'run.csv').open()) if int(x['t'])==t*N)
 name='history_'+'_'.join(r[k] for k in ['L','chem','seed','mode','rate','arm','t'])
 s=np.fromfile(d/(name+'.bin'),dtype='<i4').reshape(N,11)
 assert np.array_equal(s[:,0]>=0,ids>0) and np.array_equal(s[:,10][ids>0],rules[ids>0])
 assert np.array_equal(s[b[:,3],0],b[:,6])
 q=e[e[:,0]<t*N];key=4*q[:,2]+q[:,3];last=np.full(4*N,-1,dtype=np.int64)
 np.maximum.at(last,key,np.arange(len(q)));live=last>=0;live[live]=q[last[live],1]==0
 live=live.reshape(N,4); ii,dd=np.where(live);jj=nb[ii,dd];rec=q[last.reshape(N,4)[ii,dd]]
 assert np.all(ids[ii]>0) and np.all(ids[jj]>0) and np.array_equal(rec[:,4],ids[ii]) and np.array_equal(rec[:,5],ids[jj])
 assert np.all(live.sum(1)<=1) and np.all(np.bincount(jj,minlength=N)<=1) and not np.any(live[jj,dd^1])
 row=next(x for x in csv.DictReader((d/'joins.csv').open()) if int(x['sweep'])==t)
 assert int(row['bonds'])==len(ii)
 groups={k:dict(n=0,activation={},assembly={}) for k in ['outgoing','incoming','unlinked']}
 for i in np.flatnonzero(ids):
  for direction in range(4):
   j=nb[i,direction];k=nb[i,direction^1]
   if not ids[k]:continue
   g='outgoing' if live[i,direction^1] else 'incoming' if live[k,direction] else 'unlinked'
   a={m for m in range(4) if s[j,1]>0 and s[j,2+m]>0}
   z={4*m+n for m in range(4) for n in range(4) if s[j,0]<0 and s[j,6+m]>0 and s[j,2+n]>0}
   ms=metrics(rules[i],rules[k],[a,z]);groups[g]['n']+=1
   for kind,m in zip(['activation','assembly'],ms):
    m['strict_cost_eligible']=m['strict_eligible']*int(s[i,1]>0)
    m['both_blocked_cost_available']=m['both_blocked_compound_available']*int(s[i,1]>0)
    add(groups[g][kind],m)
 return groups
rows=[]
for seed in range(260900,260908):
 for t,arms in [(512,['I']),(768,['I','B','U']),(1024,['I','B','U'])]:
  for arm in arms:rows.append(dict(seed=seed,t=t,arm=arm,groups=scan(root/str(seed)/'runs'/arm,t)))
gens=[[1,0,3,2,5,4,7,6],[0,3,2,1,4,7,6,5],[0,1,2,7,4,5,6,3],[0,2,1,3,4,6,5,7],[0,1,4,5,2,3,6,7]]
P=[sum(v<<(3*i) for i,v in enumerate(p)) for p in gens]
fixture=[]
for i,p in enumerate(P):
 for j,q in enumerate(P):
  a,b,c=map(products,[p,q,comp(p,q)])
  row=dict(i=i,j=j,actor=[sorted(x) for x in a],partner=[sorted(x) for x in b],compound=[sorted(x) for x in c],activation={},assembly={})
  for f in range(16):
   for v in range(16):
    aa={m for m in range(4) if f>>m&1};zz={4*m+n for m in range(4) for n in range(4) if v>>m&1 and f>>n&1}
    z=metrics(p,q,[aa,zz]);add(row['activation'],z[0]);add(row['assembly'],z[1])
  fixture.append(row)
assert len(rows)==56 and len(fixture)==25
out.mkdir(exist_ok=False);(out/'results.json').write_text(json.dumps(dict(rows=rows,fixture=fixture),indent=2)+'\n')
print(json.dumps(dict(rows=rows,fixture=fixture),separators=(',',':')))
