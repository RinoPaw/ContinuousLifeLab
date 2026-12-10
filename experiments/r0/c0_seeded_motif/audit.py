"""Audit immutable C0 seeded motif trajectories and fresh cross-parent renewal."""
import csv,json,sys,hashlib
from pathlib import Path
import numpy as np
root=Path(sys.argv[1]).resolve();L=32;N=L*L;H=2048*N
R=np.array([[7,4,6,5,1,3,2,0],[4,7,6,5,0,3,2,1],[1,0,2,3,7,5,6,4]],dtype=np.int64)
R=(R*(1<<(3*np.arange(8)))).sum(axis=1)
S=np.array([4,5,2])
site=np.arange(N);y=site//L;x=site%L
patch=(abs(y-L//2)<=2)&(abs(x-L//2)<=2)
local=(y>=L//2-4)&(y<L//2+4)&(x>=L//2-4)&(x<L//2+4)
def read(d,f,w):return np.fromfile(d/f,dtype='<u8').reshape(-1,w).astype(np.int64)
def rows(d,f):return list(csv.DictReader((d/f).open()))
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def comp(a,b):
 a,b=np.broadcast_arrays(a,b);c=np.zeros(a.shape,dtype=np.int64)
 for i in range(8):c|=((a>>(3*((b>>(3*i))&7)))&7)<<(3*i)
 return c
def label(r):
 z=np.full(len(r),-1,dtype=np.int64)
 for j,v in enumerate(R):z[r==v]=j
 return z
def binc(c):return np.bincount(c[c>=0],minlength=3).tolist()
def snapname(r):return 'history_'+'_'.join(r[k] for k in ['L','chem','seed','mode','rate','arm','t'])+'.bin'
out=[]
for seed in range(260900,260908):
 initial=None
 for arm in 'MHD':
  d=root/'runs'/f'{seed}_{arm}'
  manifest=json.loads((d/'manifest.json').read_text())
  assert all(digest(d/f)==h for f,h in manifest.items())
  h=read(d,'lineage.bin',8);e=read(d,'events.bin',8);f=read(d,'flux.bin',10)
  assert all(np.all(np.diff(a[:,0])>=0) for a in [h,e,f])
  born=h[h[:,1]!=2];birth=h[h[:,1]==1];dead=h[h[:,1]==2];init=h[h[:,1]==0]
  n=int(born[:,2].max())+1;assert np.array_equal(born[:,2],np.arange(1,n))
  rule=np.full(n,0xffffffff,dtype=np.int64);species=np.full(n,-1,dtype=np.int64);pos=np.full(n,-1,dtype=np.int64)
  bt=np.full(n,H,dtype=np.int64);dt=np.full(n,H,dtype=np.int64)
  rule[born[:,2]]=born[:,7];species[born[:,2]]=born[:,6];pos[born[:,2]]=born[:,3];bt[born[:,2]]=born[:,0];dt[dead[:,2]]=dead[:,0]
  assert len(np.unique(dead[:,2]))==len(dead) and np.all(dt[1:]>=bt[1:])
  cl=label(rule)
  seeded=init[patch[init[:,3]],2];assert len(seeded)==6 and binc(cl[seeded])==[2,2,2]
  assert np.all(species[seeded]==S[cl[seeded]])
  assert not np.any(cl[init[~patch[init[:,3]],2]]>=0)
  t,_,child,loc,pa,pb,g,r=birth.T;partner=pb>0
  assert np.all(pa>0) and np.all(bt[pa]<=t) and np.all(dt[pa]>t)
  assert np.all(bt[pb[partner]]<=t[partner]) and np.all(dt[pb[partner]]>t[partner])
  ay,ax=pos[pa]//L,pos[pa]%L;cy,cx=loc//L,loc%L
  assert np.all(np.minimum((ay-cy)%L,(cy-ay)%L)+np.minimum((ax-cx)%L,(cx-ax)%L)==1)
  opp=((2*ay-cy)%L)*L+(2*ax-cx)%L
  assert np.array_equal(pos[pb[partner]],opp[partner])
  P,Q=rule[pa],rule[pb]
  z0=4*((P>>9)&3)+((P>>12)&3);z1=4*((P>>3)&3)+((P>>6)&3)
  assert np.all((g==z0)|(g==z1))
  assert np.all(np.where(partner,((g==z0)&(r==comp(Q,P)))|((g==z1)&(r==comp(P,Q))),r==P))
  act=e[e[:,1]==0];assert len(np.unique(act[:,0]))==len(act)
  aid=act[:,5];assert np.all(bt[aid]<=act[:,0]) and np.all(dt[aid]>act[:,0])
  assert np.array_equal(rule[aid],act[:,7]) and np.array_equal(pos[aid],act[:,2]) and np.array_equal(species[aid],act[:,6])
  assert np.array_equal(act[:,4],act[:,7]&3)
  ix=np.searchsorted(act[:,0],f[:,1]);assert np.all(ix<len(act));src=act[ix]
  assert len(np.unique(f[:,1]))==len(f) and np.array_equal(src[:,0],f[:,1]) and np.array_equal(src[:,5],f[:,2]) and np.array_equal(src[:,6],f[:,3]) and np.array_equal(src[:,7],f[:,4]) and np.array_equal(src[:,2],f[:,5]) and np.array_equal(src[:,4],f[:,7]//4)
  assert np.array_equal(f[:,0],t) and np.array_equal(f[:,6:9],birth[:,[2,6,7]]) and np.array_equal(f[:,9],loc) and np.all(f[:,1]<=t)
  # Check actual site and rule occupancy at every snapshot against lineage.
  snapshots=[]
  for row in rows(d,'run.csv'):
   T=int(row['t']);a=np.fromfile(d/snapname(row),dtype='<i4').reshape(N,11);q=a[:,0]>=0
   mass=a[:,2:6].sum(0)+a[:,6:10].sum(0)+np.bincount(a[q,0]//4,minlength=4)+np.bincount(a[q,0]%4,minlength=4)
   energy=int(a[:,1].sum()+a[:,6:10].sum())
   assert mass.tolist()==[int(row['mass'+str(k)]) for k in range(4)]
   assert energy==int(row['energy']) and energy+int(row['heat'])==int(row['e0'])+int(row['feed'])
   assert np.bincount(a[q,0],minlength=16).tolist()==[int(row['p'+str(k)]) for k in range(16)]
   alive=init[:,2] if T==0 else born[(born[:,0]<T)&(dt[born[:,2]]>=T),2]
   assert len(np.unique(pos[alive]))==len(alive) and len(alive)==q.sum()
   assert np.array_equal(a[pos[alive],0],species[alive]) and np.array_equal(a[pos[alive],10],rule[alive])
   cls=cl[alive];sp=(cls>=0)&(species[alive]==S[np.maximum(cls,0)])
   snapshots.append(dict(sweep=T//N,triad=binc(cls),same_species=binc(cls[sp]),local=binc(cls[local[pos[alive]]]),seed_alive=int(np.isin(alive,seeded).sum()),occupancy=len(alive)))
   if T==0:
    assert not np.any(a[:,6:10]);assert np.all(a[:,1]==2)
    if initial is None:initial=a.copy()
    else:
     assert np.array_equal(a[~patch],initial[~patch]) and np.array_equal(a[:,1:10],initial[:,1:10])
     assert np.array_equal(np.bincount(a[q,0],minlength=16),np.bincount(initial[initial[:,0]>=0,0],minlength=16))
     if arm=='H':assert np.array_equal(q,initial[:,0]>=0)
    if arm=='M':
     assert label(a[:,10])[15*L+15:15*L+18].tolist()==[0,1,2]
     assert label(a[:,10])[16*L+15:16*L+18].tolist()==[2,1,0]
  cc,aa,bb=cl[child],cl[pa],cl[pb]
  tri=(cc>=0)&(aa>=0)&(bb>=0)&(cc!=aa)&(cc!=bb)&(aa!=bb)
  cross=tri&(f[:,2]==pb);fresh=(t>=512*N)&(f[:,1]>=512*N)&(bt[pa]>0)&(bt[pb]>0)
  m=t>=512*N;late=t>=1024*N;srccl=cl[f[:,2]]
  def window(mask):
   return dict(births=int(mask.sum()),local_births=int((mask&local[loc]).sum()),triad_births=binc(cc[mask]),same_species_births=binc(cc[mask&(cc>=0)&(g==S[np.maximum(cc,0)])]),composition=binc(cc[mask&tri]),cross_partner=binc(cc[mask&cross]),material_either=binc(cc[mask&tri&((f[:,2]==pa)|(f[:,2]==pb))]),material_other_triad=binc(cc[mask&tri&(srccl>=0)&(f[:,2]!=pa)&(f[:,2]!=pb)]),fresh_cross=binc(cc[mask&cross&fresh]),copy=binc(cc[mask&(cc>=0)&(~partner)]),other_birth=binc(cc[mask&(cc>=0)&(~tri)&partner]))
  lr={int(z['sweep']):z for z in rows(d,'local.csv') if int(z['width'])==8}
  diff=lambda k:int(lr[2048][k])-int(lr[512][k])
  out.append(dict(seed=seed,arm=arm,snapshots=snapshots,all=window(np.ones(len(t),bool)),post512=window(m),post1024=window(late),net_activated_import=diff('imports')-diff('exports'),activations=len(act),birth_records=len(birth),manifest_files=len(manifest)))
(root/'audit_results.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,separators=(',',':')))
