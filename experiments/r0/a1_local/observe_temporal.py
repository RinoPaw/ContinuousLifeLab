"""Temporal observer for consumed material; not a prestate replay or acceptance audit."""
import sys,json
from pathlib import Path
import numpy as np
N=4096
def read(d,f,k):return np.fromfile(d/f,dtype='<u8').reshape(-1,k).astype(np.int64)
def quant(x):return np.quantile(x,[.1,.5,.9,.99]).tolist() if len(x) else None
def scan(d):
    h=read(d,'lineage.bin',8);f=read(d,'flux.bin',10)
    born=h[h[:,1]!=2];birth=h[h[:,1]==1];death=h[h[:,1]==2]
    n=int(born[:,2].max())+1;u=born[:,2];r=born[:,7]
    F=np.full(n,-1);loc=np.full(n,-1);bt=np.full(n,-1);dt=np.full(n,2048*N)
    y=4*((r>>3)&3)+((r>>6)&3);z=4*((r>>9)&3)+((r>>12)&3)
    F[u]=(r&3)*256+16*np.minimum(y,z)+np.maximum(y,z)
    loc[u]=born[:,3];bt[u]=born[:,0];dt[death[:,2]]=death[:,0]
    assert np.array_equal(birth[:,2],f[:,6])
    reg=lambda i:(i//64//32)*2+i%64//32
    out=[]
    for lo,hi,origin in [(512,1024,512),(1024,1536,1024),(1536,1920,1536)]+[(x,x+128,1024) for x in range(1024,1536,128)]:
        for A,B in ((108,313),(313,108)):
            m=(birth[:,0]>=lo*N)&(birth[:,0]<hi*N)&(reg(birth[:,3])==2)&(F[birth[:,2]]==B)
            k=birth[m];v=f[m];i=v[:,2];a=v[:,1];t=k[:,0];age=(t-a)/N
            assert np.all(a>=bt[i]) and np.all(t>=a)
            counterpart=(F[i]==A)&(reg(loc[i])==2)
            def mat(q):
                died=q&(dt[i]<t)
                pre=q&(a<origin*N)
                old=q&(a>=origin*N)&(bt[i]<origin*N)
                new=q&(a>=origin*N)&(bt[i]>=origin*N)
                assert pre.sum()+old.sum()+new.sum()==q.sum()
                return dict(n=int(q.sum()),age_quantiles=quant(age[q]),age_ge=[int((q&(age>=x)).sum()) for x in (64,128,256,512)],dead=int(died.sum()),post_death_gap=quant((t[died]-dt[i[died]])/N),pre_material=int(pre.sum()),old_carrier_new_material=int(old.sum()),new_carrier_new_material=int(new.sum()),new_source_ids=int(len(np.unique(i[new]))))
            def carrier(j):
                q=(F[j]==A)&(reg(loc[j])==2)&(j!=0)
                new=q&(bt[j]>=origin*N)
                return dict(n=int(q.sum()),new=int(new.sum()),new_ids=int(len(np.unique(j[new]))))
            out.append(dict(window=[lo,hi],origin=origin,source=A,target=B,births=len(k),all_material=mat(np.ones(len(k),bool)),local_counterpart_material=mat(counterpart),executor=carrier(k[:,4]),partner=carrier(k[:,5])))
    return out
root=Path(sys.argv[1])
runs=[('baseline',root/'sham/64_261600_N')]+[(f'd{d}_arm{a}',root/'branches'/f'd{d}_arm{a}') for d in (0,1) for a in (1,2)]
print(json.dumps([dict(run=name,rows=scan(path)) for name,path in runs],separators=(',',':')))
