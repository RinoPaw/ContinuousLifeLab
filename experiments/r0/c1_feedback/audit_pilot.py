"""Independent prefix and snapshot checks, descriptive fresh-material outputs."""
import csv,json,sys,hashlib
from pathlib import Path
import numpy as np
root=Path(sys.argv[1]);N=1024;L=32;on=1024*N;H=2048*N
def read(d,f,w):return np.fromfile(d/f,dtype='<u8').reshape(-1,w)
def csvrows(d,f):return list(csv.DictReader((d/f).open()))
def digest(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def snapname(r):return 'history_'+'_'.join(r[k] for k in ['L','chem','seed','mode','rate','arm','t'])
S=root/'runs'/'S'
grid=np.arange(N).reshape(L,L);site=np.arange(N)
nb=np.stack([np.roll(grid,-1,0),np.roll(grid,1,0),np.roll(grid,-1,1),np.roll(grid,1,1)],axis=-1).reshape(N,4)
edge=np.stack([2*site,2*nb[:,1],2*site+1,2*nb[:,3]+1],axis=1)
assert np.array_equal(edge,edge[nb,np.arange(4)^1])
prefix={}
for f,w in [('contacts.bin',8),('lineage.bin',8),('events.bin',8),('flux.bin',10)]:
 a=read(S,f,w);prefix[f]=a[a[:,0]<on].copy()
old_snap=[snapname(r) for r in csvrows(S,'run.csv') if int(r['t'])<=on]
rows=[]
for arm in 'SAUR':
 d=root/'runs'/arm;h=read(d,'lineage.bin',8);e=read(d,'contacts.bin',8);f=read(d,'flux.bin',10);v=read(d,'events.bin',8)
 for name,a in [('contacts.bin',e),('lineage.bin',h),('events.bin',v),('flux.bin',f)]:
  assert np.array_equal(a[a[:,0]<on],prefix[name]),(arm,name)
 for name in old_snap:
  for ext in ['.bin','.bound','.edges']:assert digest(d/(name+ext))==digest(S/(name+ext))
 for name in ['metrics.csv','contacts.csv']:
  assert [r for r in csvrows(d,name) if int(r['sweep'])<=1024]==[r for r in csvrows(S,name) if int(r['sweep'])<=1024]
 snapshots=csvrows(d,'run.csv')
 for r in snapshots:
  a=np.fromfile(d/(snapname(r)+'.bin'),dtype='<i4').reshape(N,11)
  g=a[:,0];q=g>=0
  mass=a[:,2:6].sum(0)+a[:,6:10].sum(0)+np.bincount(g[q]//4,minlength=4)+np.bincount(g[q]%4,minlength=4)
  assert not np.fromfile(d/(snapname(r)+'.bound'),dtype='<i4').any()
  assert mass.tolist()==[int(r['mass'+str(k)]) for k in range(4)]
  assert np.bincount(g[q],minlength=16).tolist()==[int(r['p'+str(k)]) for k in range(16)]
  energy=int(a[:,1].sum()+a[:,6:10].sum())
  assert energy==int(r['energy']) and energy+int(r['heat'])==int(r['e0'])+int(r['feed'])
 c={int(r['sweep']):r for r in csvrows(d,'contacts.csv')}
 m={int(r['sweep']):r for r in csvrows(d,'metrics.csv')}
 born=h[h[:,1]!=2];birthtime=np.zeros(int(born[:,2].max())+1,dtype=np.int64)
 birthtime[born[:,2]]=born[:,0]
 first=np.full(len(birthtime),H,dtype=np.int64)
 form=e[e[:,1]==0];np.minimum.at(first,form[:,4],form[:,0].astype(np.int64));np.minimum.at(first,form[:,5],form[:,0].astype(np.int64))
 key=edge[e[:,2],e[:,3]]
 states=np.full(2*N,-1,dtype=np.int64);last=0;sample=[]
 for t in range(0,2049,16):
  if t==0:steps=np.array(e[:,0],copy=True)
  end=int(np.searchsorted(steps,t*N,'left'))
  if end>last:np.maximum.at(states,key[last:end],np.arange(last,end))
  last=end
  ix=states[states>=0];present=e[ix[e[ix,1]==0]]
  assert len(present)==int(c[t]['bonds'])
  assert -int(present[:,6].sum())==int(c[t]['contact_energy'])
  if t>1024:
   sample.append([t,len(present),int(((birthtime[present[:,4]]>=on)&(birthtime[present[:,5]]>=on)).sum())])
 assert last==len(e)
 def window(start):
  z=f[f[:,0]>=start*N];fresh=z[z[:,1]>=on]
  diff=lambda tab,k:int(tab[2048][k])-int(tab[start][k])
  assert len(z)==diff(m,'birth')
  ids=fresh[:,6]
  return dict(birth=len(z),fresh=len(fresh),legacy=len(z)-len(fresh),fresh_joined=int((first[ids]<H).sum()),activation=diff(m,'activation'),death=diff(m,'death'),eligible_act=diff(m,'eligible_act'),eligible_birth=diff(m,'eligible_birth'),active_pass=diff(c,'active_pass'),active_try=diff(c,'active_try'),free_pass=diff(c,'free_pass'),free_try=diff(c,'free_try'),final_bonds=int(c[2048]['bonds']),mean_new_pair_edges=float(np.mean([r[2] for r in sample if r[0]>start])),mean_total_edges=float(np.mean([r[1] for r in sample if r[0]>start])))
 w=window(1024);late=window(1536)
 assert w['free_pass']==w['free_try']
 if arm=='A':assert w['active_pass']==w['active_try']
 rows.append(dict(arm=arm,full=w,late=late,snapshots=len(snapshots),sampled_contact_edges=sample))
result=dict(prefix_counts={k:len(v) for k,v in prefix.items()},prefix_snapshot_count=len(old_snap),rows=rows,calibration=json.loads((root/'calibration.json').read_text()))
(root/'pilot_results.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,separators=(',',':')))
