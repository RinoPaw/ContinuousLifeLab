import sys,json
from pathlib import Path
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import numpy as np
N=4096;L=64
def one(arg):
 root,s,arm=arg;d=Path(root)/f'64_{s}_{arm}'
 h=np.fromfile(d/'lineage.bin',dtype='<u8').reshape(-1,8).astype(np.int64);b=h[h[:,1]!=2];u=b[:,2];g=b[:,6];r=b[:,7];n=int(u.max())+1
 F=np.full(n,-1,dtype=int);loc=np.full(n,-1,dtype=int)
 x=r&3;y=4*((r>>3)&3)+((r>>6)&3);z=4*((r>>9)&3)+((r>>12)&3)
 F[u]=(x*16+np.minimum(y,z))*16+np.maximum(y,z);loc[u]=b[:,3]
 k=h[(h[:,1]==1)&(h[:,0]>=512*N)&(h[:,0]<1536*N)];p=loc[k[:,4]];j=k[:,3];a=F[k[:,4]];c=F[k[:,2]];t=k[:,0]//N;prod=k[:,6]
 assert np.all(p>=0) and np.all(a>=0) and np.all(c>=0)
 out=[]
 for w in (16,32):
  ntiles=L//w;tp=(p//L//w)*ntiles+(p%L//w);tj=(j//L//w)*ntiles+(j%L//w)
  v=tp==tj
  # choose highest reciprocal count in discovery only; no future-action or treatment outcomes
  counts=Counter(zip(tj[v&(t<1024)].tolist(),a[v&(t<1024)].tolist(),c[v&(t<1024)].tolist()))
  cand=[(min(n,counts[tile,y,x]),tile,x,y) for (tile,x,y),n in counts.items() if x<y and counts[tile,y,x]>0]
  m,tile,A,B=max(cand,default=(0,-1,-1,-1),key=lambda x:(x[0],-x[1],-x[2],-x[3]))
  q=dict(width=w,discovery_min=m,tile=int(tile),A=int(A),B=int(B),windows=[])
  for lo in (512,1024):
   wins=[]
   for X,Y in ((A,B),(B,A)):
    mask=v&(tj==tile)&(t>=lo)&(t<lo+512)
    edge=mask&(a==X)&(c==Y)
    ctrl=mask&(a!=A)&(a!=B)&(c!=A)&(c!=B)
    block=((t-lo)//64).astype(int)
    T=np.zeros((8,16),int);C=np.zeros((8,16),int)
    np.add.at(T,(block[edge],prod[edge]),1);np.add.at(C,(block[ctrl],prod[ctrl]),1)
    caps=np.minimum(T,C).sum(axis=1)
    wins.append(dict(source=int(X),target=int(Y),target_count=int(T.sum()),control_count=int(C.sum()),matched_capacity=int(caps.sum()),blocks=caps.tolist(),target_by_product=T.tolist(),control_by_product=C.tolist()))
   q['windows'].append(wins)
  out.append(q)
 return dict(seed=s,arm=arm,scales=out)
if __name__=='__main__':
 root=Path(sys.argv[1]);jobs=json.loads((root/'sham_complete.json').read_text())
 with ProcessPoolExecutor(max_workers=8) as ex:rows=list(ex.map(one,[(str(root/'sham'),s,a) for s,a in jobs]))
 (root/'local_feasibility.json').write_text(json.dumps(rows,separators=(',',':')))
 for arm in ('N','B'):
  for w in (16,32):
   z=[r['scales'][0 if w==16 else 1] for r in rows if r['arm']==arm]
   d=np.array([r['discovery_min'] for r in z]);f=np.array([min(x['target_count'] for x in r['windows'][1]) for r in z]);cap=np.array([min(x['matched_capacity'] for x in r['windows'][1]) for r in z]);blocks=np.array([min(sum(v>0 for v in x['blocks']) for x in r['windows'][1]) for r in z])
   print(arm,w,json.dumps(dict(n=len(z),discovery_quantiles=np.quantile(d,[0,.25,.5,.75,1]).tolist(),held_quantiles=np.quantile(f,[0,.25,.5,.75,1]).tolist(),capacity_quantiles=np.quantile(cap,[0,.25,.5,.75,1]).tolist(),at_least_16_matched=int(sum(cap>=16)),at_least_32_matched=int(sum(cap>=32)),all8_blocks=int(sum(blocks==8)))))
