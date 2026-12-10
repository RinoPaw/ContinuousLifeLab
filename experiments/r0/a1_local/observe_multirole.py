"""Observed assembly/activation/partner provenance; not a counterfactual audit."""
import sys,json
from pathlib import Path
from collections import Counter
import numpy as np
N=4096
def read(d,f,k):return np.fromfile(d/f,dtype='<u8').reshape(-1,k).astype(np.int64)
def scan(d):
    h=read(d,'lineage.bin',8);f=read(d,'flux.bin',10)
    born=h[h[:,1]!=2];birth=h[h[:,1]==1];death=h[h[:,1]==2]
    n=int(born[:,2].max())+1;u=born[:,2];r=born[:,7]
    F=np.full(n,-1);loc=np.full(n,-1);dt=np.full(n,2048*N)
    y=4*((r>>3)&3)+((r>>6)&3);z=4*((r>>9)&3)+((r>>12)&3)
    F[u]=(r&3)*256+16*np.minimum(y,z)+np.maximum(y,z)
    loc[u]=born[:,3];dt[death[:,2]]=death[:,0]
    assert np.array_equal(birth[:,2],f[:,6])
    reg=lambda i:(i//64//32)*2+i%64//32
    out=[]
    for lo,hi in ((512,1024),(1024,1536),(1536,1920)):
        for A,B in ((108,313),(313,108)):
            m=(birth[:,0]>=lo*N)&(birth[:,0]<hi*N)&(reg(birth[:,3])==2)&(F[birth[:,2]]==B)
            k=birth[m];v=f[m]
            ids=np.column_stack((k[:,4],v[:,2],k[:,5]))
            cls=F[ids];assert np.all(cls[:,:2]>=0)
            hit=cls==A
            local=(reg(loc[ids])==2)&(ids!=0)
            mask=hit@np.array([1,2,4])
            localmask=(hit&local)@np.array([1,2,4])
            signatures=Counter(map(tuple,cls.tolist()))
            actors=Counter(cls[:,0].tolist())
            num=len(k)
            out.append(dict(window=[lo,hi],source=A,target=B,births=num,mask=np.bincount(mask,minlength=8).tolist(),local_mask=np.bincount(localmask,minlength=8).tolist(),no_partner=int((ids[:,2]==0).sum()),activator_dead_before_birth=int((dt[ids[:,1]]<k[:,0]).sum()),counterpart_activator_dead=int((hit[:,1]&(dt[ids[:,1]]<k[:,0])).sum()),distinct_signatures=len(signatures),distinct_actors=len(actors),effective_signatures=(num*num/sum(v*v for v in signatures.values())) if num else None,top_actor_share=max(actors.values())/num if num else None))
    return out
root=Path(sys.argv[1])
runs=[('baseline',root/'sham/64_261600_N')]+[(f'd{d}_arm{a}',root/'branches'/f'd{d}_arm{a}') for d in (0,1) for a in (1,2)]
print(json.dumps([dict(run=name,rows=scan(path)) for name,path in runs],separators=(',',':')))
