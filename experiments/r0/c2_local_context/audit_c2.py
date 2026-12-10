"""Read-only replay of local directed bonds and context access."""
import csv,json,sys,hashlib
from pathlib import Path
import numpy as np
root=Path(sys.argv[1]);L=32;N=L*L;on=512*N;H=1024*N
cal=json.loads((root/'calibration.json').read_text());p=cal['p']
def read(d,f,w):return np.fromfile(d/f,dtype='<u8').reshape(-1,w).astype(np.int64)
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def evalp(a,i):return (int(a)>>(3*i))&7
def comp(a,b):return sum(evalp(a,evalp(b,i))<<(3*i) for i in range(8))
def F(r):
 a=4*(evalp(r,1)&3)+(evalp(r,2)&3);b=4*(evalp(r,3)&3)+(evalp(r,4)&3)
 return 256*(r&3)+16*min(a,b)+max(a,b)
def nb(i,d):return ((i//L+(d==0)-(d==1))%L)*L+(i%L+(d==2)-(d==3))%L
def direction(i,j):return next(d for d in range(4) if nb(i,d)==j)
def csvrows(d,f):return list(csv.DictReader((d/f).open()))
def snapname(r):return 'history_'+'_'.join(r[k] for k in ['L','chem','seed','mode','rate','arm','t'])
ref=root/'runs/I';o=root/'runs/O'
legacy=[f.name for f in ref.iterdir() if f.name not in ['manifest.json','joins.bin','joins.csv','contexts.bin']]
assert all(digest(ref/f)==digest(o/f) for f in legacy)
prefix={}
for f,w in [('lineage.bin',8),('events.bin',8),('flux.bin',10),('joins.bin',8),('contexts.bin',9)]:
 a=read(ref,f,w);prefix[f]=a[a[:,0]<on].copy()
snaps=[snapname(r) for r in csvrows(ref,'run.csv') if int(r['t'])<=on]
out=[]
for arm in ['O','I','B','U']:
 d=root/'runs'/arm
 h=read(d,'lineage.bin',8);j=read(d,'joins.bin',8);c=read(d,'contexts.bin',9);e=read(d,'events.bin',8);f=read(d,'flux.bin',10)
 for name,a in [('lineage.bin',h),('events.bin',e),('flux.bin',f),('joins.bin',j),('contexts.bin',c)]:
  assert np.all(np.diff(a[:,0])>=0)
  if arm!='O' or name not in ['joins.bin','contexts.bin']:assert np.array_equal(a[a[:,0]<on],prefix[name]),(arm,name)
 for name in snaps:
  for ext in ['.bin','.edges']:assert digest(d/(name+ext))==digest(ref/(name+ext))
 for r in csvrows(d,'run.csv'):
  a=np.fromfile(d/(snapname(r)+'.bin'),dtype='<i4').reshape(N,11);g=a[:,0];q=g>=0
  mass=a[:,2:6].sum(0)+a[:,6:10].sum(0)+np.bincount(g[q]//4,minlength=4)+np.bincount(g[q]%4,minlength=4)
  assert mass.tolist()==[int(r['mass'+str(k)]) for k in range(4)]
  assert np.bincount(g[q],minlength=16).tolist()==[int(r['p'+str(k)]) for k in range(16)]
  energy=int(a[:,1].sum()+a[:,6:10].sum());assert energy==int(r['energy']) and energy+int(r['heat'])==int(r['e0'])+int(r['feed'])
 # Merge event categories with exact native ordering within tick.
 born=h[h[:,1]!=2];births=h[h[:,1]==1];acts=e[e[:,1]==0];n=int(born[:,2].max())+1
 rule=np.zeros(n,dtype=np.int64);site=np.full(n,-1,dtype=np.int64);bt=np.full(n,H,dtype=np.int64)
 rule[born[:,2]]=born[:,7];site[born[:,2]]=born[:,3];bt[born[:,2]]=born[:,0]
 assert np.array_equal(born[:,2],np.arange(1,n))
 occ=[0]*N;ports=[[0,0] for _ in range(N)];edges={};formed=broken=forced=energy=0;offered=linked_used=used=0
 context={int(r[3]):r for r in c};assert len(context)==len(c)
 # init, forced removal, death, birth+context, normal join
 schedule=[(int(r[0]),{0:0,2:2,1:3}[int(r[1])],k) for k,r in enumerate(h)]
 schedule += [(int(r[0]),1 if r[1]==2 else 4,k) for k,r in enumerate(j)]
 schedule.sort()
 metrics=csvrows(d,'joins.csv');sample_index=0;samples=[]
 def sample(bound):
  nonlocal_dummy=0
  r=metrics[bound//(16*N)]
  assert [int(r[k]) for k in ['bonds','formed','broken','forced','bond_energy','bond_heat','offered','linked_offer','used']]==[len(edges),formed,broken,forced,energy,-energy,offered,linked_used,used]
  if bound>on:
   samples.append([bound//N,len(edges),int(sum(bt[occ[i]]>=on and bt[occ[k]]>=on for i,k in edges))])
 for t,phase,k in schedule:
  while sample_index<len(metrics) and int(metrics[sample_index]['sweep'])*N<=t:
   sample(int(metrics[sample_index]['sweep'])*N);sample_index+=1
  if phase in (0,2,3):
   _,kind,id0,i,pa,pb,g,r=h[k];i=int(i);id0=int(id0)
   if kind==0:assert not occ[i];occ[i]=id0
   elif kind==2:
    assert occ[i]==id0 and ports[i]==[0,0];occ[i]=0
   else:
    assert not occ[i] and occ[site[pa]]==pa
    a=int(site[pa]);di=direction(a,i);opp=nb(a,di^1);partner=occ[opp]
    z0=4*(evalp(rule[pa],3)&3)+(evalp(rule[pa],4)&3);z1=4*(evalp(rule[pa],1)&3)+(evalp(rule[pa],2)&3)
    assert g in (z0,z1)
    if partner:
     row=context.pop(id0)
     linked=(a,opp) in edges or (opp,a) in edges
     assert tuple(row[:5])==(t,pa,partner,id0,int(linked)) and tuple(row[6:8])==(a,di^1) and 0<=row[8]<2**53
     access=t<on or arm in ['O','I'] or (arm=='B' and linked) or (arm=='U' and row[8]/2**53<p)
     assert bool(row[5])==access and pb==(partner if access else 0)
     offered+=1;linked_used+=linked;used+=access
    else:assert id0 not in context and pb==0
    if pb:
     assert (g==z0 and r==comp(rule[pb],rule[pa])) or (g==z1 and r==comp(rule[pa],rule[pb]))
    else:assert r==rule[pa]
    occ[i]=id0
  else:
   _,why,i,di,a,b,m,live=j[k];i=int(i);q=nb(i,int(di))
   assert occ[i]==a and occ[q]==b and a and b
   affinity=int(evalp(rule[a],2*di)==evalp(rule[b],2*(di^1)))+int(evalp(rule[a],2*di+1)==evalp(rule[b],2*(di^1)+1))
   assert m==affinity
   if why==0:
    assert (i,q) not in edges and (q,i) not in edges and not ports[i][0] and not ports[q][1]
    ports[i][0]=q+1;ports[q][1]=i+1;edges[i,q]=m;formed+=1;energy-=m
   else:
    assert edges.pop((i,q))==m and ports[i][0]==q+1 and ports[q][1]==i+1
    ports[i][0]=ports[q][1]=0;energy+=m
    if why==1:broken+=1
    else:forced+=1
   assert live==len(edges)
 while sample_index<len(metrics):
  sample(int(metrics[sample_index]['sweep'])*N);sample_index+=1
 assert not context
 # Source links, exact child records
 ix=np.searchsorted(acts[:,0],f[:,1]);assert np.all(ix<len(acts));a=acts[ix]
 assert len(np.unique(f[:,1]))==len(f)
 assert np.array_equal(a[:,0],f[:,1]) and np.array_equal(a[:,5],f[:,2]) and np.array_equal(a[:,6],f[:,3]) and np.array_equal(a[:,7],f[:,4]) and np.array_equal(a[:,2],f[:,5]) and np.array_equal(a[:,4],f[:,7]//4)
 assert np.array_equal(f[:,0],births[:,0]) and np.array_equal(f[:,6:9],births[:,[2,6,7]]) and np.array_equal(f[:,9],births[:,3])
 old=set(F(r) for r in born[born[:,0]<on,7])
 def window(start):
  b=births[:,0]>=start*N;q=c[:,0]>=start*N;z=births[b];ff=f[b];ctx=c[q]
  classes=set(F(r) for r in z[:,7]);newids={int(x[2]) for x in z if F(x[7]) not in old}
  return dict(birth=len(z),fresh=int((ff[:,1]>=on).sum()),activation=int((acts[:,0]>=start*N).sum()),offered=len(ctx),linked=int(ctx[:,4].sum()),used=int(ctx[:,5].sum()),rules=len(set(z[:,7])),classes=len(classes),new_classes=len(classes-old),new_class_births=len(newids),new_class_assembly=int(np.isin(z[:,4],list(newids)).sum()),new_class_material=int(np.isin(ff[:,2],list(newids)).sum()),mean_new_pair_edges=float(np.mean([r[2] for r in samples if r[0]>start])),mean_total_edges=float(np.mean([r[1] for r in samples if r[0]>start])))
 out.append(dict(arm=arm,joins=len(j),births=len(births),activations=len(acts),context_rows=len(c),snapshot_rows=len(csvrows(d,'run.csv')),full=window(512),late=window(768),samples=samples))
result=dict(calibration=cal,legacy_files=len(legacy),prefix={k:len(v) for k,v in prefix.items()},prefix_snapshots=len(snaps),rows=out)
(root/'results.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,separators=(',',':')))
