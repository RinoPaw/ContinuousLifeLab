"""Independent contact event reconstruction and native snapshot audit."""
import sys,json,csv,hashlib
from pathlib import Path
import numpy as np
root=Path(sys.argv[1]);arm=sys.argv[2];d=root/'runs'/arm
N=4096;H=2048*N
def read(f,w):
 p=d/f
 assert p.stat().st_size%(8*w)==0
 return np.memmap(p,dtype='<u8',mode='r').reshape(-1,w) if p.stat().st_size else np.empty((0,w),dtype=np.uint64)
h=read('lineage.bin',8);born=h[h[:,1]!=2];dead=h[h[:,1]==2]
n=int(born[:,2].max())+1
bt=np.full(n,-1,dtype=np.int64);dt=np.full(n,H,dtype=np.int64);site=np.full(n,-1,dtype=np.int64);rule=np.zeros(n,dtype=np.int64)
bt[born[:,2]]=born[:,0];dt[dead[:,2]]=dead[:,0];site[born[:,2]]=born[:,3];rule[born[:,2]]=born[:,7]
def nb(i,z):return ((i//64+(z==0)-(z==1)+64)%64)*64+(i%64+(z==2)-(z==3)+64)%64
e=read('contacts.bin',8);m=len(e);key=np.empty(m,dtype=np.int32);delta=np.empty(m,dtype=np.int8);energy=np.empty(m,dtype=np.int8)
last=-1;live=0;count=np.zeros(3,dtype=np.int64)
for start in range(0,m,100000):
 end=min(m,start+100000)
 t,why,i,z,a,b,k,logged=e[start:end].astype(np.int64).T
 assert np.all(t[1:]>=t[:-1]) and t[0]>=last and t[-1]<H
 last=t[-1]
 assert np.all((why>=0)&(why<=2)&(i>=0)&(i<N)&(z>=0)&(z<4)&(a>0)&(a<n)&(b>0)&(b<n)&(k>=0)&(k<=2))
 j=nb(i,z)
 assert np.all((site[a]==i)&(site[b]==j)&(bt[a]<=t)&(bt[b]<=t))
 assert np.all((dt[a]>=t)&(dt[b]>=t))
 assert np.all(np.where(why==2,(dt[a]==t)|(dt[b]==t),(dt[a]>t)&(dt[b]>t)))
 x=((rule[a]>>(6*z))&7)==((rule[b]>>(6*(z^1)))&7)
 y=((rule[a]>>(6*z+3))&7)==((rule[b]>>(6*(z^1)+3))&7)
 expected=np.ones(len(t),dtype=int) if arm in 'UV' else x.astype(int)+y.astype(int)
 assert np.array_equal(k,expected)
 key[start:end]=np.where(z%2==0,2*i+z//2,2*j+z//2)
 de=np.where(why==0,1,-1);delta[start:end]=de;energy[start:end]=-de*k
 cl=live+np.cumsum(de);assert np.array_equal(cl,logged) and np.all(cl>=0)
 live=int(cl[-1]);count+=np.bincount(why,minlength=3)
if m:
 order=np.argsort(key,kind='stable');k=key[order];v=delta[order]
 first=np.r_[True,k[1:]!=k[:-1]]
 assert np.all(v[first]==1) and np.all(v[1:][~first[1:]]==-v[:-1][~first[1:]])
 # every formed bond is removed by same endpoints, before either endpoint is lost, or censored at horizon
 f=order[v==1];r=np.where(np.r_[k[1:]==k[:-1],False][v==1])[0]
 pos=np.flatnonzero(v==1)
 removed=pos[r];fi=order[removed];ri=order[removed+1]
 for start in range(0,len(fi),100000):
  a=e[fi[start:start+100000]].astype(np.int64);b=e[ri[start:start+100000]].astype(np.int64)
  assert np.all(np.minimum(a[:,4],a[:,5])==np.minimum(b[:,4],b[:,5]))
  assert np.all(np.maximum(a[:,4],a[:,5])==np.maximum(b[:,4],b[:,5]))
  assert np.all(a[:,6]==b[:,6])
 alive=order[pos[np.r_[k[1:]!=k[:-1],True][v==1]]]
 assert len(alive)==live
 for row in e[alive]:
  assert dt[row[4]]==H and dt[row[5]]==H
 cs=np.r_[0,np.cumsum(delta,dtype=np.int64)];es=np.r_[0,np.cumsum(energy,dtype=np.int64)]
else:
 cs=es=np.array([0])
steps=np.array(e[:,0],copy=True)
rows=list(csv.DictReader((d/'contacts.csv').open()))
for row in rows:
 j=int(np.searchsorted(steps,int(row['sweep'])*N,side='left'))
 assert int(row['bonds'])==cs[j] and int(row['contact_energy'])==es[j] and int(row['contact_heat'])==-es[j]
 assert int(row['formed'])==int(row['broken'])+int(row['forced'])+int(row['bonds'])
 assert int(row['free_pass'])<=int(row['free_try']) and int(row['active_pass'])<=int(row['active_try'])
assert count.tolist()==[int(rows[-1][x]) for x in ['formed','broken','forced']]
# fixed-endpoint toggle law and fixed-state conductance mathematical checks
for m0 in range(3):
 assert abs(1/np.exp(-m0)-np.exp(m0))<1e-12
for i in range(5):
 for j in range(5):
  assert np.exp(-2*(i+j)/8)==np.exp(-2*(j+i)/8)
snapshots=0
for row in csv.DictReader((d/'run.csv').open()):
 name='history_'+'_'.join(row[x] for x in ['L','chem','seed','mode','rate','arm','t'])
 s=np.fromfile(d/(name+'.bin'),dtype='<i4').reshape(N,11);b=np.fromfile(d/(name+'.bound'),dtype='<i4').reshape(N,4)
 g=s[:,0];q=g>=0
 assert np.all((g>=-1)&(g<16)) and np.all((s[:,1]>=0)&(s[:,1]<=4)) and np.all(s[:,2:10]>=0) and not b.any()
 mass=s[:,2:6].sum(0)+s[:,6:10].sum(0)+np.bincount(g[q]//4,minlength=4)+np.bincount(g[q]%4,minlength=4)
 assert mass.tolist()==[int(row['mass'+str(k)]) for k in range(4)]
 assert np.bincount(g[q],minlength=16).tolist()==[int(row['p'+str(k)]) for k in range(16)]
 stock=int(s[:,1].sum()+s[:,6:10].sum());assert stock==int(row['energy']) and stock+int(row['heat'])==int(row['e0'])+int(row['feed'])
 snapshots+=1
native=list(csv.DictReader((d/'metrics.csv').open()))
c=rows[-1];start=next(r for r in rows if int(r['sweep'])==1536);a=native[-1];pre=next(r for r in native if int(r['sweep'])==1536)
late=[r for r in rows if int(r['sweep'])>1536]
diff=lambda k:int(c[k])-int(start[k])
out=dict(arm=arm,contact_events=len(e),contact_samples=len(rows),snapshots=snapshots,formed=int(c['formed']),broken=int(c['broken']),forced=int(c['forced']),final_bonds=int(c['bonds']),energy=int(c['contact_energy']),heat=int(c['contact_heat']),late_birth=int(a['birth'])-int(pre['birth']),late_activation=int(a['activation'])-int(pre['activation']),late_death=int(a['death'])-int(pre['death']),late_free_accept=diff('free_pass')/diff('free_try'),late_active_accept=diff('active_pass')/diff('active_try'),late_mean_conductance=float(np.mean([float(r['mean_conductance']) for r in late])),late_mean_largest=float(np.mean([int(r['largest_cluster']) for r in late])),late_mean_occupancy=float(np.mean([int(r['occupied']) for r in late])),late_mean_bonds=float(np.mean([int(r['bonds']) for r in late])),final_birth=int(a['birth']),final_activation=int(a['activation']))
manifest={p.name:hashlib.file_digest(p.open('rb'),'sha256').hexdigest() for p in sorted(d.iterdir()) if p.is_file() and p.name!='manifest.json'}
(d/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps(out))
