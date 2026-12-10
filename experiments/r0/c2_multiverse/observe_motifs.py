"""Endpoint motif recurrence; uses only independently executed C2 multiverse data."""
import json,sys
from pathlib import Path
import numpy as np
root=Path(sys.argv[1]);L=32;N=L*L
site=np.arange(N);grid=site.reshape(L,L)
nb=np.stack([np.roll(grid,-1,0),np.roll(grid,1,0),np.roll(grid,-1,1),np.roll(grid,1,1)],axis=-1).reshape(N,4)
i=np.repeat(site,4);di=np.tile(np.arange(4),N);j=nb[i,di]
tile=(i//L//8)*4+i%L//8
def F(r):
 a=4*((r>>3)&3)+((r>>6)&3);b=4*((r>>9)&3)+((r>>12)&3)
 return 256*(r&3)+16*np.minimum(a,b)+np.maximum(a,b)
def snap(h,e,t):
 births=h[(h[:,1]!=2)&(h[:,0]<t*N)]
 deaths=h[(h[:,1]==2)&(h[:,0]<t*N),2]
 b=births[~np.isin(births[:,2],deaths)]
 assert len(np.unique(b[:,3]))==len(b)
 ids=np.zeros(N,dtype=np.int64);rules=np.zeros(N,dtype=np.int64)
 ids[b[:,3]]=b[:,2];rules[b[:,3]]=b[:,7]
 q=e[e[:,0]<t*N];keys=4*q[:,2]+q[:,3];last=np.full(4*N,-1,dtype=np.int64)
 np.maximum.at(last,keys,np.arange(len(q)))
 present=last>=0;present[present]=q[last[present],1]==0
 elig=(ids[i]>0)&(ids[j]>0)
 assert np.all(~present|elig)
 return ids,rules,present,elig,last
def stats(mask,z,old,new,subset):
 _,inv=np.unique(z[mask],axis=0,return_inverse=True)
 n=np.bincount(inv);a=np.bincount(inv,weights=(old&subset)[mask]);b=np.bincount(inv,weights=new[mask])
 return dict(expected=float(np.sum(a*b/n)),origin=int(a.sum()),nondegenerate=int(a[(b>0)&(b<n)].sum()))
rows=[]
for seed in range(260900,260908):
 for arm in 'IBU':
  d=root/str(seed)/'runs'/arm
  h=np.fromfile(d/'lineage.bin',dtype='<u8').reshape(-1,8).astype(np.int64)
  e=np.fromfile(d/'joins.bin',dtype='<u8').reshape(-1,8).astype(np.int64)
  a,r,x,eligible0,ep0=snap(h,e,512);b,s,y,eligible,ep1=snap(h,e,1024)
  changed=(a[i]!=b[i]).astype(int)+(a[j]!=b[j]).astype(int)
  m=(((s[i]>>(6*di))&7)==((s[j]>>(6*(di^1)))&7)).astype(int)+(((s[i]>>(6*di+3))&7)==((s[j]>>(6*(di^1)+3))&7))
  changed=np.where(eligible0,changed,3)
  z=np.column_stack([tile,di,m,changed])
  rec=x&y;both=changed==2;f0=F(r);f1=F(s);sameF=(f0[i]==f1[i])&(f0[j]==f1[j])
  rows.append(dict(seed=seed,arm=arm,origin=int(x.sum()),final=int(y.sum()),recurrent=int(rec.sum()),uninterrupted=int((rec&(ep0==ep1)).sum()),both_replaced=int((rec&both).sum()),same_F_pair=int((rec&sameF).sum()),both_replaced_same_F=int((rec&both&sameF).sum()),eligible_null=stats(eligible,np.zeros((4*N,1)),x,y,np.ones(4*N,bool)),stratified_null=stats(eligible,z,x,y,np.ones(4*N,bool)),both_replaced_null=stats(eligible,z,x,y,both)))
(root/'motif_results.json').write_text(json.dumps(rows,indent=2)+'\n')
print(json.dumps(rows,separators=(',',':')))
