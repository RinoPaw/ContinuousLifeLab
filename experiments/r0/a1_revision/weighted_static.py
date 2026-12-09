import json,sys
from pathlib import Path
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import numpy as np
p,q=map(Path,sys.argv[1:3])
def one(j):
 L,s,arm=j;N=L*L;d=(q if arm in ('PA','PS') else p)/f'{L}_{s}_{arm}'
 h=np.fromfile(d/'lineage.bin',dtype='<u8').reshape(-1,8).astype(np.int64);e=np.fromfile(d/'events.bin',dtype='<u8').reshape(-1,8).astype(np.int64)
 b=h[h[:,1]!=2];dead=h[h[:,1]==2];birth=h[h[:,1]==1];u=b[:,2];n=int(u.max())+1
 g=b[:,6];r=b[:,7];a=r&3;x=4*((r>>3)&3)+((r>>6)&3);y=4*((r>>9)&3)+((r>>12)&3)
 role=np.zeros(n,dtype=int);role[u]=((g*4+a)*16+np.minimum(x,y))*16+np.maximum(x,y);bt=np.full(n,-1);bt[u]=b[:,0];dt=np.full(n,2048*N);dt[dead[:,2]]=dead[:,0]
 old=u[(bt[u]<1536*N)&(dt[u]>=1536*N)];new=u[(bt[u]>=1536*N)&(bt[u]<2048*N)&(dt[u]>=2048*N)]
 act=e[(e[:,1]==0)&(e[:,0]>=1536*N)&(e[:,0]<2048*N),5];ab=birth[(birth[:,0]>=1536*N)&(birth[:,0]<2048*N),4];active=np.isin(new,np.union1d(act,ab))
 return dict(L=L,seed=s,arm=arm,ref=Counter(map(int,role[old])),new=Counter(map(int,role[new])),active=Counter(map(int,role[new[active]])))
def overlap(a,b):return sum(min(n,b[k]) for k,n in a.items())/max(1,sum(a.values()))
jobs=json.loads((p/'complete.json').read_text())['runs']+[(L,s,arm) for L in (32,64) for s in range(261200,261208) for arm in ('PA','PS')]
with ThreadPoolExecutor(max_workers=8) as ex:rows=list(ex.map(one,jobs))
out=[]
for r in rows:
 ref=next(z['ref'] for z in rows if z['L']==r['L'] and z['seed']==r['seed'] and z['arm']=='N')
 a,b,c=r['ref'],r['new'],r['active']
 out.append(dict(L=r['L'],seed=r['seed'],arm=r['arm'],denominator=sum(a.values()),roles=len(a),weighted=overlap(a,b),active=overlap(a,c),common_N=overlap(ref,b),common_N_active=overlap(ref,c),common_coverage=sum(v for k,v in ref.items() if k in a)/sum(ref.values()),unweighted=len(set(a)&set(b))/len(a)))
(q/'weighted_static.json').write_text(json.dumps(out,indent=2))
for L in (32,64):
 for arm in ('N','P','B','R','BR','PA','PS'):
  z=[r for r in out if r['L']==L and r['arm']==arm];print(L,arm,json.dumps({k:float(np.mean([r[k] for r in z])) for k in ('denominator','weighted','active','common_N','common_N_active','common_coverage','unweighted')}))
