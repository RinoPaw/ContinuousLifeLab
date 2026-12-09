import pathlib,json,numpy as np
import sys
p=pathlib.Path(sys.argv[1])
def cls(g,r):
 a=int(r)&3;b=4*((int(r)>>3)&3)+((int(r)>>6)&3);c=4*((int(r)>>9)&3)+((int(r)>>12)&3)
 return int(g)*1024+a*256+min(b,c)*16+max(b,c)
sites=np.arange(1024)
M=((sites[None,:]//32-sites[:,None]//32)%32<8)&((sites[None,:]%32-sites[:,None]%32)%32<8)
def score(a,z,mem):
 pairs={}
 for i,(u,v) in enumerate(zip(a,z)):
  if u!=v:pairs.setdefault((int(u),int(v)),[]).append(i)
 cand=sorted([(min(len(ids),len(pairs[v,u])),u,v) for (u,v),ids in pairs.items() if u<v and (v,u) in pairs],reverse=True)
 best=0
 for n,u,v in cand:
  if n<=best:break
  best=max(best,int(np.minimum(mem[pairs[u,v]].sum(0),mem[pairs[v,u]].sum(0)).max()))
 return best
rows=[]
for seed in range(160,168):
 b=np.fromfile(p/f'flux_2_{seed}.bin',dtype='<u8').reshape(-1,10)
 b=b[b[:,0]<524288]
 a=np.array([cls(g,r) for g,r in b[:,3:5]])
 z=np.array([cls(g,r) for g,r in b[:,7:9]])
 mem=(M[:,b[:,5].astype(int)]&M[:,b[:,9].astype(int)]).T.copy()
 groups={}
 for i,v in enumerate(b):groups.setdefault((int(v[0])//32768,int(v[3]),int(v[7])),[]).append(i)
 rng=np.random.default_rng(2601200+seed)
 native=score(a,z,mem);null=[]
 for k in range(39):
  idx=np.arange(len(b))
  for ids in groups.values():idx[ids]=rng.permutation(ids)
  null.append(score(a[idx],z[idx],mem))
 rows.append(dict(seed=seed,native=native,null_mean=float(np.mean(null)),null_max=max(null),p=(1+sum(x>=native for x in null))/40,null=null))
print(json.dumps(rows))
