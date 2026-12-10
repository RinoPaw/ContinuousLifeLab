"""Read-only exploratory observer for existing smoke data; never acceptance or gate scoring."""
import sys,json
from pathlib import Path
import numpy as np
N=4096
def observe(h,e,A,B,tile,w,windows=((1024,1536),(1536,1920))):
    born=h[h[:,1]!=2];birth=h[h[:,1]==1];death=h[h[:,1]==2]
    n=int(born[:,2].max())+1;ids=born[:,2]
    F=np.full(n,-1);loc=np.full(n,-1);bt=np.full(n,-1);dt=np.full(n,2048*N)
    r=born[:,7];y=4*((r>>3)&3)+((r>>6)&3);z=4*((r>>9)&3)+((r>>12)&3)
    F[ids]=(r&3)*256+16*np.minimum(y,z)+np.maximum(y,z)
    loc[ids]=born[:,3];bt[ids]=born[:,0];dt[death[:,2]]=death[:,0]
    reg=lambda i:(i//64//w)*(64//w)+i%64//w
    a=e[e[:,1]==0];u=a[:,5];t=a[:,0]
    assert np.all(bt[u]>=0)
    m=(t>=bt[u])&(t<bt[u]+128*N)
    act=np.bincount(u[m],minlength=n)
    u=birth[:,4];t=birth[:,0]
    assert np.all(bt[u]>=0)
    m=(t>=bt[u])&(t<bt[u]+128*N)
    ass=np.bincount(u[m],minlength=n)
    out=[]
    for lo,hi in windows:
        k=birth[(birth[:,0]>=lo*N)&(birth[:,0]<hi*N)]
        child=k[:,2];actor=k[:,4]
        local=reg(k[:,3])==tile
        both=local&(reg(loc[actor])==tile)
        direct=both&(F[actor]==A)&(F[child]==B)
        target=local&(F[child]==B)
        reverse=both&(F[actor]==B)&(F[child]==A)
        bg=local&(F[child]!=A)&(F[child]!=B)
        def stat(mask):
            v=child[mask];pt=float(np.maximum(0,np.minimum(dt[v]-bt[v],128*N)).sum()/N)
            return dict(births=len(v),active=int(np.count_nonzero(act[v]+ass[v])),activation=int(act[v].sum()),assembly=int(ass[v].sum()),person_sweeps=pt)
        out.append(dict(window=[lo,hi],direct=stat(direct),other_target=stat(target&~direct),target=stat(target),background=stat(bg),reverse_births=int(reverse.sum())))
    return out
def read(d,f,k):return np.fromfile(d/f,dtype='<u8').reshape(-1,k).astype(np.int64)
def main(root):
    out=[]
    for d in sorted((root/'branches').iterdir()):
        arm,tile,w,A,B,block,*q=map(int,(root/'plans'/(d.name+'.txt')).read_text().split())
        rows=observe(read(d,'lineage.bin',8),read(d,'events.bin',8),A,B,tile,w)
        out.append(dict(branch=d.name,A=A,B=B,tile=tile,rows=rows))
    return out
if __name__=='__main__': print(json.dumps(main(Path(sys.argv[1])),separators=(',',':')))
