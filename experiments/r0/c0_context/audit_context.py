"""Verify common history and realized native rule construction."""
import csv,json,sys,hashlib
from pathlib import Path
import numpy as np
root=Path(sys.argv[1])
def read(d,f,w):return np.fromfile(d/f,dtype='<u8').reshape(-1,w).astype(np.int64)
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def comp(a,b):
 a,b=np.broadcast_arrays(a,b);c=np.zeros(a.shape,dtype=np.int64)
 for i in range(8):c|=((a>>(3*((b>>(3*i))&7)))&7)<<(3*i)
 return c
def inv(a):
 b=np.zeros(a.shape,dtype=np.int64)
 for i in range(8):b|=i<<(3*((a>>(3*i))&7))
 return b
def F(r):
 a=4*((r>>3)&3)+((r>>6)&3);b=4*((r>>9)&3)+((r>>12)&3)
 return 256*(r&3)+16*np.minimum(a,b)+np.maximum(a,b)
def loadcsv(d):return list(csv.DictReader((d/'run.csv').open()))
def snapshot_name(r):return 'history_'+'_'.join(r[k] for k in ['L','chem','seed','mode','rate','arm','t'])
out=[]
for L in [32,64]:
 N=L*L;on=1024*N;H=2048*N
 ref=root/'runs'/f'{L}_S'
 pref={}
 for name,w in [('lineage.bin',8),('events.bin',8),('flux.bin',10)]:
  a=read(ref,name,w);pref[name]=a[a[:,0]<on].copy()
 snap=[snapshot_name(r) for r in loadcsv(ref) if int(r['t'])<=on]
 for arm,mode in [('S',2),('C',1),('J',3)]:
  d=root/'runs'/f'{L}_{arm}'
  h=read(d,'lineage.bin',8);ev=read(d,'events.bin',8);flux=read(d,'flux.bin',10)
  for name,a in [('lineage.bin',h),('events.bin',ev),('flux.bin',flux)]:
   assert np.all(np.diff(a[:,0])>=0) and np.array_equal(a[a[:,0]<on],pref[name]),(L,arm,name)
  for name in snap:
   for ext in ['.bin','.edges']:assert digest(d/(name+ext))==digest(ref/(name+ext)),(L,arm,name,ext)
  for r in loadcsv(d):
   a=np.fromfile(d/(snapshot_name(r)+'.bin'),dtype='<i4').reshape(N,11)
   g=a[:,0];q=g>=0
   mass=a[:,2:6].sum(0)+a[:,6:10].sum(0)+np.bincount(g[q]//4,minlength=4)+np.bincount(g[q]%4,minlength=4)
   assert mass.tolist()==[int(r['mass'+str(k)]) for k in range(4)]
   assert np.bincount(g[q],minlength=16).tolist()==[int(r['p'+str(k)]) for k in range(16)]
   energy=int(a[:,1].sum()+a[:,6:10].sum())
   assert energy==int(r['energy']) and energy+int(r['heat'])==int(r['e0'])+int(r['feed'])
  born=h[h[:,1]!=2];births=h[h[:,1]==1];dead=h[h[:,1]==2];n=int(born[:,2].max())+1
  assert np.array_equal(born[:,2],np.arange(1,n))
  idrule=np.zeros(n,dtype=np.int64);idspecies=np.full(n,-1,dtype=np.int64);idsite=np.full(n,-1,dtype=np.int64)
  bt=np.full(n,H,dtype=np.int64);dt=np.full(n,H,dtype=np.int64)
  idrule[born[:,2]]=born[:,7];idspecies[born[:,2]]=born[:,6];idsite[born[:,2]]=born[:,3];bt[born[:,2]]=born[:,0];dt[dead[:,2]]=dead[:,0]
  assert len(np.unique(dead[:,2]))==len(dead) and np.all(dt[1:]>=bt[1:])
  t= births[:,0];child=births[:,2];pa=births[:,4];pb=births[:,5];p=idrule[pa];q=idrule[pb];childrule=births[:,7]
  assert np.all(pa>0) and np.all(bt[pa]<=t) and np.all(dt[pa]>t)
  has=pb>0
  assert np.all(bt[pb[has]]<=t[has]) and np.all(dt[pb[has]]>t[has])
  # Native actor is neighbor of child; partner at the opposite neighbor.
  x=idsite[pa]//L;y=idsite[pa]%L;cx=births[:,3]//L;cy=births[:,3]%L
  assert np.all((np.minimum((x-cx)%L,(cx-x)%L)+np.minimum((y-cy)%L,(cy-y)%L))==1)
  opp=((2*x-cx)%L)*L+(2*y-cy)%L
  assert np.array_equal(idsite[pb[has]],opp[has])
  z0=4*((p>>9)&3)+((p>>12)&3);z1=4*((p>>3)&3)+((p>>6)&3)
  zz=births[:,6];assert np.all((zz==z0)|(zz==z1))
  m=np.where(t<on,2,mode)
  c0=comp(q,p);c1=comp(p,q);cj=comp(p,comp(q,inv(p)))
  ok=np.where(~has|(m==1),childrule==p,np.where(m==2,((zz==z0)&(childrule==c0))|((zz==z1)&(childrule==c1)),childrule==cj))
  assert np.all(ok),(L,arm,'rule composition')
  act=ev[ev[:,1]==0];acttime=act[:,0]
  assert len(np.unique(acttime))==len(acttime)
  aid=act[:,5];assert np.all(bt[aid]<=acttime) and np.all(dt[aid]>acttime)
  assert np.array_equal(idrule[aid],act[:,7]) and np.array_equal(idsite[aid],act[:,2]) and np.array_equal(idspecies[aid],act[:,6])
  assert np.array_equal(act[:,4],act[:,7]&3)
  ix=np.searchsorted(acttime,flux[:,1]);assert np.all(ix<len(act))
  src=act[ix]
  assert len(np.unique(flux[:,1]))==len(flux)
  assert np.array_equal(src[:,0],flux[:,1]) and np.array_equal(src[:,5],flux[:,2]) and np.array_equal(src[:,6],flux[:,3]) and np.array_equal(src[:,7],flux[:,4]) and np.array_equal(src[:,2],flux[:,5]) and np.array_equal(src[:,4],flux[:,7]//4)
  assert np.array_equal(flux[:,6],child) and np.array_equal(flux[:,0],t) and np.array_equal(flux[:,7],zz) and np.array_equal(flux[:,8],childrule) and np.array_equal(flux[:,9],births[:,3])
  assert np.all(flux[:,1]<=flux[:,0])
  allF=F(idrule);oldF=np.unique(F(born[born[:,0]<on,7]));oldR=np.unique(born[born[:,0]<on,7])
  newF=~np.isin(allF,oldF);newR=~np.isin(idrule,oldR);newF[0]=False;newR[0]=False
  changed=allF[child]!=allF[pa];hidden=(~changed)&(childrule!=p)
  firstAct=np.full(n,H);np.minimum.at(firstAct,aid,acttime)
  firstBirth=np.full(n,H);np.minimum.at(firstBirth,pa,t)
  firstUsed=np.full(n,H);np.minimum.at(firstUsed,flux[:,2],flux[:,0])
  def window(start):
   b=t>=start*N;a=acttime>=start*N;ids=child[b];changed_ids=child[b&changed];hidden_ids=child[b&hidden]
   def fate(ids):
    return dict(n=len(ids),acted=int((firstAct[ids]<H).sum()),assembled=int((firstBirth[ids]<H).sum()),material_used=int((firstUsed[ids]<H).sum()))
   return dict(birth=int(b.sum()),activation=int(a.sum()),death=int((dead[:,0]>=start*N).sum()),distinct_rules=len(np.unique(childrule[b])),distinct_F=len(np.unique(allF[ids])),new_rules=len(np.unique(idrule[ids[newR[ids]]])),new_F=len(np.unique(allF[ids[newF[ids]]])),new_F_births=int(newF[ids].sum()),changed_F=fate(changed_ids),hidden_rule=fate(hidden_ids),new_F_carriers=fate(ids[newF[ids]]),activation_by_new_F=int(newF[aid[a]].sum()),assembly_by_new_F=int(newF[pa[b]].sum()),fresh_material_birth=int((flux[b,1]>=on).sum()),material_from_new_F=int(newF[flux[b,2]].sum()),with_partner=int(has[b].sum()))
  out.append(dict(size=L,arm=arm,mode=mode,pre_F=len(oldF),pre_rules=len(oldR),prefix_counts={k:len(v) for k,v in pref.items()},prefix_snapshots=len(snap),snapshots=len(loadcsv(d)),all_births=len(births),all_activations=len(act),full=window(1024),late=window(1536)))
(root/'context_results.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,separators=(',',':')))
