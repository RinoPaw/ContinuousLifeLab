import argparse,json,csv,hashlib
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from functional_reanalysis import decode
N=4096
def digest(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def one(arg):
 base,root,j=arg;base=Path(base);root=Path(root);s,arm,A,B,scope=j;d=root/'branches'/f'{s}_{arm}_{A}_{scope}';c=base/f'64_{s}_{arm}'
 nfiles=0
 for t in (0,128,512,768,1536):
  stem=f'history_64_16_{s}_2_4_{int(t>512)}_{t*N}'
  for ext in ('bin','edges','bound'):
   f=stem+'.'+ext;assert digest(c/f)==digest(d/f),f;nfiles+=1
 for f,k in [('lineage.bin',8),('events.bin',8),('flux.bin',10),('binding.bin',5)]:
  x=np.fromfile(c/f,dtype='<u8').reshape(-1,k);y=np.fromfile(d/f,dtype='<u8').reshape(-1,k);assert np.array_equal(x[x[:,0]<1536*N],y[y[:,0]<1536*N]),f
 sh,tr=decode(c),decode(d);b,R,F,E,act,ass=tr;z=np.fromfile(d/'intervention.bin',dtype='<u8').reshape(-1,5);assert len(z)>0
 assert np.all((z[:,0]>=1536*N)&(z[:,0]<1792*N))
 def suppressed(R,F,u):return R[u]==A if scope==0 else F[u]==A%1024
 assert np.all(suppressed(R,F,z[:,4].astype(np.int64)))
 k=b[(b[:,0]>=1536*N)&(b[:,0]<1792*N)];assert not np.any(suppressed(R,F,k[:,4]))
 snapshots=0
 for row in csv.DictReader((d/'run.csv').open()):
  stem=f"history_64_16_{s}_2_4_{row['arm']}_{row['t']}"
  x=np.fromfile(d/(stem+'.bin'),dtype='<i4').reshape(N,11);v=np.fromfile(d/(stem+'.bound'),dtype='<i4').reshape(N,4);g=x[x[:,0]>=0,0]
  mass=x[:,2:6].sum(0)+x[:,6:10].sum(0)+v.sum(0)+np.bincount(g//4,minlength=4)+np.bincount(g%4,minlength=4)
  assert np.all(x[:,1:10]>=0) and np.all(v>=0) and np.all(v.sum(1)<=2) and list(mass)==[int(row[f'mass{k}']) for k in range(4)]
  assert not v[x[:,0]<0].any()
  assert int(x[:,1].sum()+x[:,6:10].sum()+v.sum())==int(row['energy']) and int(row['energy'])+int(row['heat'])==int(row['e0'])+int(row['feed']);snapshots+=1
 def scan(a):
  b,R,F,E,act,ass=a;out=[]
  for lo,hi in [(1280,1408),(1664,1792),(1792,1920)]:
   k=b[(b[:,0]>=lo*N)&(b[:,0]<hi*N)];u=k[:,2];source=suppressed(R,F,k[:,4]);v={}
   for label,target,bg in [('role',R[u]==B,(R[u]!=A)&(R[u]!=B)),('function',F[u]==B%1024,(F[u]!=A%1024)&(F[u]!=B%1024))]:
    def stat(m):
     i=u[m];return [len(i),int(np.count_nonzero(act[i]+ass[i])),int(act[i].sum()),int(ass[i].sum())]
    v[label]=dict(target=stat(target),background=stat(bg),direct=stat(target&source),other=stat(target&~source))
   out.append(v)
  return out
 sh,tr=scan(sh),scan(tr)
 out=[]
 for x,y in zip(sh,tr):
  v={}
  for k in x:
   def loss(a,b):return 1-b/a if a else None
   target=[loss(a,b) for a,b in zip(x[k]['target'],y[k]['target'])];bg=[loss(a,b) for a,b in zip(x[k]['background'],y[k]['background'])]
   direct=x[k]['direct'][0]-y[k]['direct'][0];other=y[k]['other'][0]-x[k]['other'][0]
   v[k]=dict(loss=target,background_loss=bg,specificity=[a-b if a is not None and b is not None else None for a,b in zip(target,bg)],direct_lost=direct,other_change=other,compensation=other/direct if direct>0 else None)
  out.append(v)
 assert tr[1]['function']['direct'][0]==0
 return dict(seed=s,arm=arm,A=A,B=B,scope=scope,skipped=len(z),prefix_files=nfiles,prefix_streams=4,snapshots=snapshots,sham=sh,treated=tr,effects=out)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument("root",type=Path);p.add_argument("--smoke-pilot",type=Path);p.add_argument("--old-causal",type=Path);a=p.parse_args()
 root=a.root.resolve();base=a.smoke_pilot.resolve() if a.smoke_pilot else root/'sham';jobs=json.loads((root/'complete.json').read_text())
 if a.old_causal:
  for s,arm,A,B,scope in jobs:
   if scope:continue
   x=a.old_causal/f'{s}_{arm}_{A}';y=root/'branches'/f'{s}_{arm}_{A}_{scope}'
   fs=[p.name for p in x.iterdir() if p.name!='manifest.json']
   assert all(digest(x/f)==digest(y/f) for f in fs);print('role regression',len(fs))
 with ProcessPoolExecutor(max_workers=8) as ex:rows=list(ex.map(one,[(str(base),str(root),j) for j in jobs]))
 (root/'highpower_results.json').write_text(json.dumps(rows,separators=(',',':')))
 print('audited',len(rows),'branches')
 for arm in ('N','B'):
  for scope in (0,1):
   z=[r for r in rows if r['arm']==arm and r['scope']==scope];seeds=sorted({r['seed'] for r in z})
   if not z:continue
   stat={}
   for k in ('role','function'):
    vals=[[r['effects'][1][k]['specificity'][1] for r in z if r['seed']==s] for s in seeds];v=[float(np.mean(x)) for x in vals if all(a is not None for a in x)]
    stat[k]=dict(n=len(v),mean=float(np.mean(v)),sd=float(np.std(v,ddof=1)) if len(v)>1 else None,both=sum(all(a is not None and a>0 for a in x) for x in vals),sham=np.sum([r['sham'][1][k]['target'] for r in z],axis=0).tolist(),treated=np.sum([r['treated'][1][k]['target'] for r in z],axis=0).tolist(),direct_lost=sum(r['effects'][1][k]['direct_lost'] for r in z),other_change=sum(r['effects'][1][k]['other_change'] for r in z))
   print(arm,scope,json.dumps(stat))
