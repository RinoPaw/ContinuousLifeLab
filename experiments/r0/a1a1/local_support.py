import pathlib,json,numpy as np
import sys
p=pathlib.Path(sys.argv[1])
def cls(g,r):
 a=int(r)&3;b=4*((int(r)>>3)&3)+((int(r)>>6)&3);c=4*((int(r)>>9)&3)+((int(r)>>12)&3)
 return int(g)*1024+a*256+min(b,c)*16+max(b,c)
rows=[];sites=np.arange(1024);W={}
for w in (8,16,32):
 W[w]=((sites[None,:]//32-sites[:,None]//32)%32<w)&((sites[None,:]%32-sites[:,None]%32)%32<w)
for seed in range(160,168):
 b=np.fromfile(p/f'flux_2_{seed}.bin',dtype='<u8').reshape(-1,10)
 x=np.fromfile(p/f'history_32_16_{seed}_2_4_0_524288.bin',dtype='<i4').reshape(1024,11)
 c=np.array([cls(s[0],s[10]) if s[0]>=0 else -1 for s in x])
 b=b[(b[:,0]<524288)]
 a=np.array([cls(g,r) for g,r in b[:,3:5]])
 z=np.array([cls(g,r) for g,r in b[:,7:9]])
 # Necessary upper bound on reciprocal events, before exposure normalization.
 pairs={}
 for i,(u,v) in enumerate(zip(a,z)):
  if u==v:continue
  pairs.setdefault((int(u),int(v)),[]).append(i)
 for w,M in W.items():
  best=0;best_present=0;tested=0
  for (u,v),ia in pairs.items():
   if u>=v or (v,u) not in pairs:continue
   ib=pairs[v,u];tested+=1
   for ids in (ia,ib):assert len(ids)>0
   aa=b[ia];bb=b[ib]
   ca=(M[:,aa[:,5].astype(int)]&M[:,aa[:,9].astype(int)]).sum(1)
   cb=(M[:,bb[:,5].astype(int)]&M[:,bb[:,9].astype(int)]).sum(1)
   m=np.minimum(ca,cb);best=max(best,int(m.max()))
   ok=(M[:,c==u].sum(1)>=4)&(M[:,c==v].sum(1)>=4)
   if ok.any():best_present=max(best_present,int(m[ok].max()))
  rows.append(dict(seed=seed,width=w,pairs=tested,max_reciprocal=best,max_with_presence=best_present))
print(json.dumps(rows))
