import sys,csv,json,hashlib
from pathlib import Path
import numpy as np
base,out=map(Path,sys.argv[1:3]);rows=[];audits=dict(prefix_files=0,prefix_streams=0,exact_stock=0,unchanged_state=0,local_intervals=0,energy_rows=0,mass_snapshots=0)
def readcsv(p):return [{k:int(v) for k,v in r.items()} for r in csv.DictReader(p.open())]
def state(p,L):return np.fromfile(p,dtype='<i4').reshape(L*L,11)
def region(L,w):
 i=np.arange(L*L);return (abs(i//L-(L-1)/2)<w/2)&(abs(i%L-(L-1)/2)<w/2)
def material(x):
 z=x[:,2:6].sum(0,dtype=np.int64)+x[:,6:10].sum(0,dtype=np.int64);g=x[x[:,0]>=0,0]
 return z+np.bincount(g//4,minlength=4)+np.bincount(g%4,minlength=4)
def roles(p,L,sel):
 h=np.memmap(p/'lineage.bin',dtype='<u8',mode='r').reshape(-1,8);z=h[sel[h[:,3].astype(int)]];live={};idx=0;out=[]
 for t in [512]+list(range(1536,2049,32)):
  while idx<len(z) and z[idx,0]<t*L*L:
   _,k,u,_,_,_,g,r=map(int,z[idx]);idx+=1
   if k==2:del live[u]
   else:
    b=4*((r>>3)&3)+((r>>6)&3);c=4*((r>>9)&3)+((r>>12)&3);live[u]=(g,r&3,min(b,c),max(b,c))
  if t==512:initial=set(live);labels=set(live.values());assert labels
  new={r for u,r in live.items() if u not in initial}
  out.append(dict(sweep=t,occupancy=len(live),role_new=len(labels&new)/len(labels),role_present=len(labels&set(live.values()))/len(labels),survive=len(initial&live.keys())/len(initial)))
 return out
def stock(r):return sum(r[f'v{i}'] for i in range(4))
for L in (32,64,128):
 for s in range(260900,260908):
  d=out/f'{L}_{s}';native=base/f'{L}_{s}_0';dep=base/f'{L}_{s}_16';sel=region(L,16)
  def name(t,arm,ext='bin'):return f'history_{L}_16_{s}_2_4_{arm}_{t*L*L}.{ext}'
  for t in (0,128,512,768,1536):
   for ext in ('bin','edges'):
    n=name(t,int(t>512),ext);assert (d/n).read_bytes()==(dep/n).read_bytes();audits['prefix_files']+=1
  for fname,ncol in (('lineage.bin',8),('events.bin',8),('flux.bin',10)):
   a=np.memmap(d/fname,dtype='<u8',mode='r').reshape(-1,ncol);b=np.memmap(dep/fname,dtype='<u8',mode='r').reshape(-1,ncol)
   n=int(np.searchsorted(a[:,0],1536*L*L));m=int(np.searchsorted(b[:,0],1536*L*L));assert n==m and np.array_equal(a[:n],b[:m]);audits['prefix_streams']+=1
  before=state(d/name(1536,1),L);after=state(d/name(1536,2),L);ref=state(native/name(1536,1),L)
  assert np.array_equal(after[sel,6:10],ref[sel,6:10]);audits['exact_stock']+=1
  assert np.array_equal(before[:,np.r_[0:6,10]],after[:,np.r_[0:6,10]]) and np.array_equal(before[~sel],after[~sel]);audits['unchanged_state']+=1
  ledger=readcsv(d/'rescue.csv');assert len(ledger)==1024
  assert len({(r['site'],r['species']) for r in ledger})==1024
  ins=np.zeros(4,dtype=np.int64);outs=ins.copy()
  for r in ledger:
   i,k=r['site'],r['species'];assert sel[i] and 0<=k<4 and r['before']==before[i,6+k] and r['target']==ref[i,6+k] and r['in']==max(0,r['target']-r['before']) and r['out']==max(0,r['before']-r['target']);ins[k]+=r['in'];outs[k]+=r['out']
  initial=material(state(d/name(0,0),L))
  for r in readcsv(d/'run.csv'):
   t,arm=r['t']//(L*L),r['arm'];active=t>1536 or arm==2;delta=(ins-outs) if active else np.zeros(4,dtype=np.int64)
   assert r['energy']+r['heat']==r['e0']+r['feed']+int(delta.sum());audits['energy_rows']+=1
   x=state(d/name(t,arm),L);assert np.array_equal(material(x),initial+delta) and np.array_equal(material(x),[r[f'mass{k}'] for k in range(4)]);audits['mass_snapshots']+=1
  local=readcsv(d/'local.csv')
  for w in (8,16):
   z=[r for r in local if r['width']==w];assert len(z)==130
   delta=int((after[region(L,w),6:10]-before[region(L,w),6:10]).sum())
   for a,b in zip(z,z[1:]):
    adjustment=delta if a['sweep']==b['sweep']==1536 else 0
    assert stock(b)-stock(a)==sum((b[k]-a[k])*sign for k,sign in [('activation',1),('relaxation',-1),('assembly',-1),('imports',1),('exports',-1)])+adjustment;audits['local_intervals']+=1
  vals={}
  for label,p in [('native',native),('depleted',dep),('rescue',d)]:
   zz={r['sweep']:r for r in readcsv(p/'local.csv') if r['width']==16};role=roles(p,L,sel)
   v=np.memmap(p/'flux.bin',dtype='<u8',mode='r').reshape(-1,10);v=v[(v[:,0]>=1536*L*L)&sel[v[:,9].astype(int)]]
   vals[label]=dict(births=zz[2048]['assembly']-zz[1536]['assembly'],early_births=zz[1600]['assembly']-zz[1536]['assembly'],final_stock=stock(zz[2048]),branch_stock=stock(zz[1536]),role=role[-1],series=[dict(sweep=t,stock=stock(zz[t]),births=zz[t]['assembly']-zz[1536]['assembly'],occupancy=zz[t]['occupancy']) for t in range(1536,2049,16)],roles=role,synthetic_used=int(np.sum(v[:,2]==0)))
  rows.append(dict(L=L,seed=s,added=ins.tolist(),removed=outs.tolist(),arms=vals))
  hashes={f.name:hashlib.file_digest(f.open('rb'),'sha256').hexdigest() for f in d.iterdir() if f.is_file() and f.name!='manifest.json'};(d/'manifest.json').write_text(json.dumps(hashes,indent=2))
  print('PASS',L,s,flush=True)
res={'audits':audits,'rows':rows};(out/'results.json').write_text(json.dumps(res,indent=2))
print(audits)
for L in (32,64,128):
 z=[r for r in rows if r['L']==L];print(L,{a:{'births':sum(r['arms'][a]['births'] for r in z),'early_births':sum(r['arms'][a]['early_births'] for r in z),'final_stock':sum(r['arms'][a]['final_stock'] for r in z),'role_new':float(np.mean([r['arms'][a]['role']['role_new'] for r in z])),'occ':float(np.mean([r['arms'][a]['role']['occupancy'] for r in z]))} for a in ('native','depleted','rescue')})
