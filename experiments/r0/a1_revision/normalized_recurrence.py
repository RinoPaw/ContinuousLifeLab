import sys,json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
p=Path(sys.argv[1]);selected=json.loads((p/'causal_support.json').read_text())
def one(row):
 L,s,arm=row['L'],row['seed'],row['arm'];N=L*L;A,B=row['pair'];d=p/f'{L}_{s}_{arm}'
 h=np.fromfile(d/'lineage.bin',dtype='<u8').reshape(-1,8).astype(np.int64);e=np.fromfile(d/'events.bin',dtype='<u8').reshape(-1,8).astype(np.int64)
 b=h[h[:,1]!=2];birth=h[h[:,1]==1];dead=h[h[:,1]==2];u=b[:,2];n=int(u.max())+1;g=b[:,6];r=b[:,7];a=r&3;x=4*((r>>3)&3)+((r>>6)&3);y=4*((r>>9)&3)+((r>>12)&3)
 role=np.zeros(n,dtype=int);role[u]=((g*4+a)*16+np.minimum(x,y))*16+np.maximum(x,y)
 bt=np.full(n,-1);bt[u]=b[:,0];dt=np.full(n,2048*N);dt[dead[:,2]]=dead[:,0]
 out=[]
 for lo,hi in [(512,1024),(1024,1536)]:
  k=birth[(birth[:,0]>=lo*N)&(birth[:,0]<hi*N)];v=e[(e[:,1]==0)&(e[:,0]>=lo*N)&(e[:,0]<hi*N)]
  last=np.full(n,-1);np.maximum.at(last,v[:,5],v[:,0]);np.maximum.at(last,k[:,4],k[:,0]);target=k[last[k[:,2]]>k[:,0]]
  for S,T in [(A,B),(B,A)]:
   exposure=float(np.maximum(0,np.minimum(dt[u[role[u]==S]],hi*N)-np.maximum(bt[u[role[u]==S]],lo*N)).sum()/N)
   a=int(np.sum(role[k[:,4]]==S));c=int(np.sum((role[target[:,4]]==S)&(role[target[:,2]]==T)))
   out.append(dict(lo=lo,source=S,target=T,count=c,exposure=exposure,assembly=a,rate=c/exposure*1000 if exposure else None,fraction=c/a if a else None))
 return dict(L=L,seed=s,arm=arm,pair=[A,B],windows=out)
with ThreadPoolExecutor(max_workers=8) as ex:rows=list(ex.map(one,selected))
(p/'normalized_recurrence.json').write_text(json.dumps(rows,indent=2))
for L in (32,64):
 for lo in (512,1024):
  x=[min(v['rate'] for v in r['windows'] if v['lo']==lo) for r in rows if r['L']==L]
  print(L,lo,'minimum directional events per1000 source role-sweeps',np.quantile(x,[0,.25,.5,.75,1]).tolist())
