import sys,json
from pathlib import Path
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import numpy as np
def decode(d):
 h=np.fromfile(d/'lineage.bin',dtype='<u8').reshape(-1,8).astype(np.int64);e=np.fromfile(d/'events.bin',dtype='<u8').reshape(-1,8).astype(np.int64)
 b=h[h[:,1]!=2];u=b[:,2];n=int(u.max())+1;g=b[:,6];r=b[:,7];x=r&3;y=4*((r>>3)&3)+((r>>6)&3);z=4*((r>>9)&3)+((r>>12)&3)
 F=np.zeros(n,dtype=int);F[u]=(x*16+np.minimum(y,z))*16+np.maximum(y,z);R=np.zeros(n,dtype=int);R[u]=g*1024+F[u];E=np.zeros(n,dtype=np.int64);E[u]=(g<<24)|r;bt=np.full(n,-1);bt[u]=b[:,0]
 birth=h[h[:,1]==1];a=e[e[:,1]==0];aa=a[:,5];ab=birth[:,4];at=a[:,0];tt=birth[:,0]
 act=np.bincount(aa[(at>=bt[aa])&(at<bt[aa]+128*4096)],minlength=n);ass=np.bincount(ab[(tt>=bt[ab])&(tt<bt[ab]+128*4096)],minlength=n)
 return birth,R,F,E,act,ass
def one(args):
 p,q,job=args;s,arm,A,B=job;p=Path(p);q=Path(q)
 sh=decode(p/f'64_{s}_{arm}');tr=decode(q/f'{s}_{arm}_{A}')
 b,R,F,E,act,ass=sh;u=b[(b[:,0]>=512*4096)&(b[:,0]<1024*4096),2];target=u[R[u]==B]
 c=Counter(map(int,E[target]));assert c;ex=min(c,key=lambda k:(-c[k],k));fa=A%1024;fb=B%1024
 def scan(z):
  b,R,F,E,act,ass=z;out=[]
  for lo,hi in [(1664,1792),(1792,1920)]:
   k=b[(b[:,0]>=lo*4096)&(b[:,0]<hi*4096)];u=k[:,2];actor=R[k[:,4]]
   v={}
   for label,mask,bg in [('exact',E[u]==ex,(R[u]!=A)&(R[u]!=B)),('role',R[u]==B,(R[u]!=A)&(R[u]!=B)),('function',F[u]==fb,(F[u]!=fa)&(F[u]!=fb))]:
    def stat(m):
     x=u[m];return [len(x),int(np.count_nonzero((act[x]+ass[x])>0)),int(act[x].sum()),int(ass[x].sum())]
    v[label]=dict(target=stat(mask),background=stat(bg),direct=stat(mask&(actor==A)),other=stat(mask&(actor!=A)))
   out.append(v)
  return out
 sh,tr=scan(sh),scan(tr)
 effects=[]
 for a,b in zip(sh,tr):
  q={}
  for k in a:
   def loss(x,y):return 1-y/x if x else None
   t=[loss(x,y) for x,y in zip(a[k]['target'],b[k]['target'])];bg=[loss(x,y) for x,y in zip(a[k]['background'],b[k]['background'])]
   direct=a[k]['direct'][0]-b[k]['direct'][0];other=b[k]['other'][0]-a[k]['other'][0]
   q[k]=dict(loss=t,bg_loss=bg,specificity=[x-y if x is not None and y is not None else None for x,y in zip(t,bg)],direct_lost=direct,other_change=other,compensation=other/direct if direct>0 else None)
  effects.append(q)
 return dict(seed=s,arm=arm,A=A,B=B,F_A=fa,F_B=fb,exact=ex,exact_coverage=c[ex]/len(target),sham=sh,treated=tr,effects=effects)
if __name__=='__main__':
 p,q=map(Path,sys.argv[1:3]);jobs=json.loads((q/'complete.json').read_text());assert len(jobs)==48
 with ProcessPoolExecutor(max_workers=8) as ex:rows=list(ex.map(one,[(str(p),str(q),j) for j in jobs]))
 (q/'functional_results.json').write_text(json.dumps(rows,indent=2))
 for arm in ('N','P','B'):
  z=[r for r in rows if r['arm']==arm]
  for k in ('exact','role','function'):
   v=[r['effects'][0][k] for r in z if k!='function' or r['F_A']!=r['F_B']]
   print(arm,k,'n',len(v),'loss',np.nanmean([[x if x is not None else np.nan for x in r['loss']] for r in v],axis=0).tolist(),'specificity',np.nanmean([[x if x is not None else np.nan for x in r['specificity']] for r in v],axis=0).tolist())
