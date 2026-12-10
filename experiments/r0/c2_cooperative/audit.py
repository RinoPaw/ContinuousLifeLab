"""Read-only C2-X proposal, lineage, and resource-ledger audit."""
import csv,json,sys,hashlib
from pathlib import Path
import numpy as np
root=Path(sys.argv[1]).resolve();N=1024;L=32;on=512*N;H=1024*N
def read(d,f,w):return np.fromfile(d/f,dtype='<u8').reshape(-1,w).astype(np.int64)
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def ev(p,i):return (p>>(3*i))&7
def comp(a,b):
 a,b=np.broadcast_arrays(a,b);r=np.zeros(a.shape,dtype=np.int64)
 for i in range(8):r|=ev(a,ev(b,i))<<(3*i)
 return r
def product(r,choice,act):
 return np.where(act,ev(r,0)&3,4*(ev(r,np.where(choice,1,3))&3)+(ev(r,np.where(choice,2,4))&3))
def elig(prod,act,f,v,e):
 return np.where(act,((f>>prod)&1).astype(bool)&(e>0),((f>>(prod%4))&1).astype(bool)&((v>>(prod//4))&1).astype(bool))
def nb(i,d):return ((i//L+(d==0).astype(int)-(d==1).astype(int))%L)*L+(i%L+(d==2).astype(int)-(d==3).astype(int))%L
def rows(d,f):return list(csv.DictReader((d/f).open()))
def snapname(r):return 'history_'+'_'.join(r[k] for k in ['L','chem','seed','mode','rate','arm','t'])
def lookup(keys,t,hkeys,ht,hval,default):
 out=np.full(len(keys),default,dtype=np.int64)
 for k in np.unique(keys):
  idx=np.flatnonzero(keys==k);sel=np.flatnonzero(hkeys==k)
  if not len(sel):continue
  z=np.searchsorted(ht[sel],t[idx],side='right')-1
  m=z>=0;out[idx[m]]=hval[sel[z[m]]]
 return out
result=[]
for seed in map(int,sys.argv[2:]):
 ref=root/str(seed)/'I';previous=root.parent/('c2-local-context-20261210-v1/runs' if seed==261600 else f'c2-multiverse-20261210-v1/{seed}/runs')
 prefix={}
 for name,w in [('lineage.bin',8),('events.bin',8),('flux.bin',10),('joins.bin',8),('contexts.bin',9),('proposals.bin',21)]:
  z=read(ref,name,w);prefix[name]=z[z[:,0]<on]
 snaps=[snapname(r) for r in rows(ref,'run.csv') if int(r['t'])<=on]
 for arm in 'OIRX':
  d=root/str(seed)/arm;legacy=0
  if arm in 'OI':
   for path in (previous/arm).iterdir():
    if path.name in ['manifest.json','run.err']:continue
    assert digest(path)==digest(d/path.name),(seed,arm,path.name)
    legacy+=1
  h=read(d,'lineage.bin',8);e=read(d,'events.bin',8);f=read(d,'flux.bin',10);j=read(d,'joins.bin',8);c=read(d,'contexts.bin',9);p=read(d,'proposals.bin',21)
  for name,z in [('lineage.bin',h),('events.bin',e),('flux.bin',f),('joins.bin',j),('contexts.bin',c),('proposals.bin',p)]:
   assert np.all(np.diff(z[:,0])>=0)
   if arm!='O' or name in ['lineage.bin','events.bin','flux.bin']:assert np.array_equal(z[z[:,0]<on],prefix[name]),(arm,name)
  for name in snaps:
   for ext in ['.bin','.edges']:assert digest(d/(name+ext))==digest(ref/(name+ext))
  for r in rows(d,'run.csv'):
   a=np.fromfile(d/(snapname(r)+'.bin'),dtype='<i4').reshape(N,11);g=a[:,0];q=g>=0
   mass=a[:,2:6].sum(0)+a[:,6:10].sum(0)+np.bincount(g[q]//4,minlength=4)+np.bincount(g[q]%4,minlength=4)
   assert mass.tolist()==[int(r['mass'+str(k)]) for k in range(4)]
   energy=int(a[:,1].sum()+a[:,6:10].sum())
   assert energy==int(r['energy']) and energy+int(r['heat'])==int(r['e0'])+int(r['feed'])
  born=h[h[:,1]!=2];birth=h[h[:,1]==1];n=int(born[:,2].max())+1
  assert np.array_equal(born[:,2],np.arange(1,n))
  rule=np.full(n,0xffffffff,dtype=np.int64);rule[born[:,2]]=born[:,7]
  bt=np.full(n,H,dtype=np.int64);bt[born[:,2]]=born[:,0]
  t,kind,i,di,pa,pb,P,Q,choice,bit,linked,coop,ae,te,fm,vm,donor,z,eligible,success,child=p.T;act=kind==0
  assert len(np.unique(t))==len(t) and np.all((kind==0)|(kind==1))
  assert np.all((ae>=0)&(ae<=4)&(te>=0)&(te<=4)&(fm>=0)&(fm<16)&(vm>=0)&(vm<16))
  assert np.all(np.isin(choice,[0,1])) and np.all(np.isin(bit,[0,1]))
  target=nb(i,di);partner=nb(i,di^1)
  # Same-tick initial/death before proposal, birth after proposal.
  ht=2*h[:,0]+(h[:,1]==1);hv=np.where(h[:,1]==2,0,h[:,2])
  assert np.array_equal(lookup(i,2*t,h[:,3],ht,hv,0),pa)
  assert np.array_equal(lookup(partner,2*t,h[:,3],ht,hv,0),pb)
  assert np.all(lookup(target[~act],2*t[~act],h[:,3],ht,hv,0)==0)
  assert np.array_equal(P,rule[pa]) and np.array_equal(Q,rule[pb])
  # Ordinary joins after proposal; forced removal before.
  jt=2*j[:,0]+(j[:,1]!=2);jk=4*j[:,2]+j[:,3]
  ll=lookup(4*i+(di^1),2*t,jk,jt,(j[:,1]==0).astype(int),0)
  assert np.array_equal(ll,linked)
  assert np.array_equal(coop,(t>=on)&(bit==1)&(linked==1)&(arm in 'RX'))
  expected=np.where(coop==1,Q if arm=='R' else comp(P,Q),P)
  assert np.array_equal(donor,expected) and np.array_equal(z,product(donor,choice,act))
  assert np.array_equal(eligible,elig(z,act,fm,vm,te))
  assert np.array_equal(success,(eligible==1)&((coop==0)|(ae>0)))
  ok=success==1;aa=p[ok&act];bb=p[ok&~act];av=e[e[:,1]==0]
  assert np.array_equal(av[:,[0,2,3,4,5,7]],np.column_stack([aa[:,0],aa[:,2],nb(aa[:,2],aa[:,3]),aa[:,17],aa[:,4],aa[:,6]]))
  assert np.array_equal(birth[:,[0,2,3,4,5,6]],np.column_stack([bb[:,0],bb[:,20],nb(bb[:,2],bb[:,3]),bb[:,4],bb[:,5],bb[:,17]]))
  br=np.where(bb[:,5]==0,bb[:,6],np.where(bb[:,8]==1,comp(bb[:,6],bb[:,7]),comp(bb[:,7],bb[:,6])))
  assert np.array_equal(br,birth[:,7])
  assert np.array_equal(f[:,0],birth[:,0]) and np.array_equal(f[:,6:9],birth[:,[2,6,7]]) and np.array_equal(f[:,9],birth[:,3])
  ix=np.searchsorted(aa[:,0],f[:,1]);assert np.all(ix<len(aa));src=aa[ix]
  assert len(np.unique(f[:,1]))==len(f) and np.array_equal(src[:,0],f[:,1]) and np.array_equal(src[:,4],f[:,2]) and np.array_equal(src[:,6],f[:,4]) and np.array_equal(src[:,2],f[:,5]) and np.array_equal(src[:,17],f[:,7]//4)
  assert np.array_equal(av[ix,6],f[:,3])
  # Independently derive strict novelty and both individual donor options blocked.
  p0=product(P,np.zeros(len(p),int),act);p1=product(P,np.ones(len(p),int),act)
  q0=product(Q,np.zeros(len(p),int),act);q1=product(Q,np.ones(len(p),int),act)
  strict=(z!=p0)&(z!=p1)&(z!=q0)&(z!=q1)
  blocked=~(elig(p0,act,fm,vm,te)|elig(p1,act,fm,vm,te)|elig(q0,act,fm,vm,te)|elig(q1,act,fm,vm,te))
  cost=int((ok&(coop==1)).sum())
  assert cost==int(dict(line.strip().split(',') for line in (d/'run.err').open())['cooperative_cost'])
  cohort=birth[(birth[:,0]>=on)&(birth[:,0]<768*N),2]
  coopok=ok&(coop==1)
  active_ids=np.concatenate([pa[coopok],pb[coopok]]);active_t=np.tile(t[coopok],2)
  age=active_t-bt[active_ids];assert np.all(age>=0)
  engaged=np.unique(active_ids[age<128*N])
  def window(start):
   m=t>=start*N;fm0=f[:,0]>=start*N
   dct=dict(birth=int(fm0.sum()),fresh=int((fm0&(f[:,1]>=on)).sum()),fresh_cooperative_material=int((fm0&(f[:,1]>=on)&(src[:,11]==1)).sum()),strict_cooperative_material=int((fm0&(f[:,1]>=on)&(src[:,11]==1)&strict[ok&act][ix]).sum()))
   for name,q in [('activation',act),('assembly',~act)]:
    mask=m&q;c0=mask&(coop==1);good=c0&ok
    dct[name]=dict(proposals=int(mask.sum()),linked=int((mask&(linked==1)).sum()),success=int((mask&ok).sum()),coop=int(c0.sum()),coop_success=int(good.sum()),strict=int((good&strict).sum()),both_blocked=int((good&blocked).sum()),cost_blocked=int((c0&(eligible==1)&(ae==0)).sum()))
   return dct
  result.append(dict(seed=seed,arm=arm,legacy=legacy,snapshots=len(rows(d,'run.csv')),proposals=len(p),births=len(birth),joins=len(j),cost=cost,cohort=len(cohort),cohort_cooperative=int(np.isin(cohort,engaged).sum()),full=window(512),late=window(768)))
print(json.dumps(result,separators=(',',':')))
