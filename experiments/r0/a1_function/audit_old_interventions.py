import json,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
p=Path(sys.argv[1]);N=4096
def one(j):
 s,arm,A,B=j;d=p/f'{s}_{arm}_{A}';h=np.fromfile(d/'lineage.bin',dtype='<u8').reshape(-1,8);b=h[h[:,1]!=2];u=b[:,2].astype(int);g=b[:,6];r=b[:,7];x=r&3;y=4*((r>>3)&3)+((r>>6)&3);z=4*((r>>9)&3)+((r>>12)&3);role=np.full(int(u.max())+1,-1);role[u]=((g*4+x)*16+np.minimum(y,z))*16+np.maximum(y,z)
 t=h[(h[:,1]==1)&(h[:,0]>=1536*N)&(h[:,0]<1792*N)];assert not np.any(role[t[:,4].astype(int)]==A)
 q=np.fromfile(d/'intervention.bin',dtype='<u8').reshape(-1,5);assert len(q)>0 and np.all(role[q[:,4].astype(int)]==A) and np.all((q[:,0]>=1536*N)&(q[:,0]<1792*N))
 return len(q)
with ThreadPoolExecutor(max_workers=8) as ex:r=list(ex.map(one,json.loads((p/'complete.json').read_text())))
assert len(r)==48;print('full-window old suppression audit',len(r),sum(r))
