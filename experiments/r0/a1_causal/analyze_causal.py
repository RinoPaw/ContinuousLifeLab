import json,sys,csv,hashlib
from pathlib import Path
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import numpy as np
p,q=map(Path,sys.argv[1:3]);N=4096
def scan(d,A,B):
 h=np.fromfile(d/'lineage.bin',dtype='<u8').reshape(-1,8).astype(np.int64);e=np.fromfile(d/'events.bin',dtype='<u8').reshape(-1,8).astype(np.int64)
 born=h[h[:,1]!=2];b=h[h[:,1]==1];dead=h[h[:,1]==2];n=int(born[:,2].max())+1
 role=np.zeros(n,dtype=int);bt=np.full(n,-1);dt=np.full(n,2048*N)
 u=born[:,2];g=born[:,6];r=born[:,7];x=r&3;y=4*((r>>3)&3)+((r>>6)&3);z=4*((r>>9)&3)+((r>>12)&3);role[u]=((g*4+x)*16+np.minimum(y,z))*16+np.maximum(y,z);bt[u]=born[:,0];dt[dead[:,2]]=dead[:,0]
 first=np.full(n,2**62,dtype=np.int64);a=e[e[:,1]==0];np.minimum.at(first,a[:,5],a[:,0]);np.minimum.at(first,b[:,4],b[:,0])
 out=[]
 for lo,hi in [(1280,1408),(1664,1792),(1792,1920)]:
  k=b[(b[:,0]>=lo*N)&(b[:,0]<hi*N)]
  rr=role[k[:,2]];actor=role[k[:,4]];active=first[k[:,2]]<k[:,0]+128*N
  counts=Counter(map(int,rr));ac=Counter(map(int,rr[active]));target=rr==B
  ids=u[(bt[u]<hi*N)&(dt[u]>=hi*N)&(role[u]==B)]
  initial=u[(bt[u]<1536*N)&(dt[u]>=1536*N)&(role[u]==B)]
  out.append(dict(lo=lo,hi=hi,counts=counts,active=ac,target=int(target.sum()),target_active=int((target&active).sum()),direct=int((target&(actor==A)).sum()),other=int((target&(actor!=A)).sum()),direct_active=int((target&(actor==A)&active).sum()),other_active=int((target&(actor!=A)&active).sum()),total=len(k),occupancy=len(ids),initial_survive=len(np.intersect1d(initial,ids)),initial_n=len(initial)))
 return out
def digest(f):return hashlib.file_digest(f.open('rb'),'sha256').hexdigest()
def one(job):
 s,arm,A,B=job;d=q/f'{s}_{arm}_{A}';c=p/f'64_{s}_{arm}'
 files=[]
 for t in (0,128,512,768,1536):
  stem=f'history_64_16_{s}_2_4_{int(t>512)}_{t*N}'
  for ext in ('bin','edges','bound'):
   name=stem+'.'+ext;assert digest(c/name)==digest(d/name),name;files.append(name)
 for name,cols in [('lineage.bin',8),('events.bin',8),('flux.bin',10),('binding.bin',5)]:
  a=np.fromfile(c/name,dtype='<u8').reshape(-1,cols);b=np.fromfile(d/name,dtype='<u8').reshape(-1,cols)
  assert np.array_equal(a[a[:,0]<1536*N],b[b[:,0]<1536*N]),name
 for r in csv.DictReader((d/'run.csv').open()):
  assert int(r['energy'])+int(r['heat'])==int(r['e0'])+int(r['feed'])
  stem=f"history_64_16_{s}_2_4_{r['arm']}_{r['t']}"
  x=np.fromfile(d/(stem+'.bin'),dtype='<i4').reshape(N,11);v=np.fromfile(d/(stem+'.bound'),dtype='<i4').reshape(N,4);g=x[x[:,0]>=0,0]
  mass=x[:,2:6].sum(0)+x[:,6:10].sum(0)+v.sum(0)+np.bincount(g//4,minlength=4)+np.bincount(g%4,minlength=4)
  assert list(mass)==[int(r[f'mass{k}']) for k in range(4)] and np.all(v>=0) and np.all(v.sum(1)<=2)
  assert int(x[:,1].sum()+x[:,6:10].sum()+v.sum())==int(r['energy'])
 z=np.fromfile(d/'intervention.bin',dtype='<u8').reshape(-1,5)
 assert np.all((z[:,0]>=1536*N)&(z[:,0]<1792*N))
 b,t=scan(c,A,B),scan(d,A,B)
 def loss(x,y):return 1-y/x if x else None
 y=[]
 for i in (1,2):
  u,v=b[i],t[i];keys=set(u['counts'])|set(v['counts']);keys-=set([A,B]);bg0=sum(u['counts'][k] for k in keys);bg1=sum(v['counts'][k] for k in keys);ba0=sum(u['active'][k] for k in keys);ba1=sum(v['active'][k] for k in keys)
  eligible=[k for k in keys if u['counts'][k]>=10];ll=loss(u['target'],v['target']);al=loss(u['target_active'],v['target_active']);bg=loss(bg0,bg1);ba=loss(ba0,ba1)
  y.append(dict(target_loss=ll,active_loss=al,background_loss=bg,background_active_loss=ba,specificity=None if ll is None or bg is None else ll-bg,active_specificity=None if al is None or ba is None else al-ba,background_median=float(np.median([loss(u['counts'][k],v['counts'][k]) for k in eligible])) if eligible else None,background_eligible=len(eligible),background_coverage=sum(u['counts'][k] for k in eligible)/max(1,bg0),other_change=v['other']-u['other'],direct_lost=u['direct']-v['direct']))
 assert t[1]['direct']==0
 return dict(seed=s,arm=arm,A=A,B=B,skipped=len(z),prefix_files=len(files),prefix_streams=4,sham=b,treated=t,effects=y)
if __name__=='__main__':
 jobs=json.loads((q/'complete.json').read_text())
 with ThreadPoolExecutor(max_workers=8) as ex:rows=list(ex.map(one,jobs))
 (q/'causal_results.json').write_text(json.dumps(rows,indent=2))
 compact=[]
 for r in rows:
  s,t=r['sham'][1],r['treated'][1]
  compact.append(dict(seed=r['seed'],arm=r['arm'],A=r['A'],B=r['B'],skipped=r['skipped'],sham=[s[k] for k in ('target','target_active','direct','other','total')],treated=[t[k] for k in ('target','target_active','direct','other','total')],effects=r['effects'],recovery=[r['sham'][2]['target'],r['treated'][2]['target'],r['sham'][2]['target_active'],r['treated'][2]['target_active']]))
 (q/'compact.json').write_text(json.dumps(compact,indent=2))
 print('PASS',len(rows),'branches')
 for arm in ('N','P','B'):
  v=[r for r in compact if r['arm']==arm]
  if not v:continue
  print(arm,json.dumps(dict(n=len(v),skipped=sum(r['skipped'] for r in v),sham=np.sum([r['sham'] for r in v],axis=0).tolist(),treated=np.sum([r['treated'] for r in v],axis=0).tolist(),means={k:float(np.mean([r['effects'][0][k] for r in v if r['effects'][0][k] is not None])) for k in ('target_loss','active_loss','background_loss','specificity','active_specificity')},both_target_loss=sum(all(r['effects'][0]['target_loss'] is not None and r['effects'][0]['target_loss']>0 for r in v if r['seed']==s) for s in set(r['seed'] for r in v)))))
