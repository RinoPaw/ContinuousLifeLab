import pathlib,json,numpy as np
import sys
p=pathlib.Path(sys.argv[1])
def label(g,r):
 r=int(r);a=r&3;b=4*((r>>3)&3)+((r>>6)&3);c=4*((r>>9)&3)+((r>>12)&3)
 return int(g)*1024+a*256+min(b,c)*16+max(b,c)
s=np.arange(1024);M=((s[None,:]//32-s[:,None]//32)%32<8)&((s[None,:]%32-s[:,None]%32)%32<8)
def select(a,z,mem):
 pairs={}
 for i,(u,v) in enumerate(zip(a,z)):
  if u!=v:pairs.setdefault((int(u),int(v)),[]).append(i)
 best=(0,-1,-1,-1)
 for (u,v),ids in sorted(pairs.items()):
  if u>=v or (v,u) not in pairs:continue
  score=np.minimum(mem[ids].sum(0),mem[pairs[v,u]].sum(0));w=int(score.argmax())
  if score[w]>best[0]:best=(int(score[w]),w,u,v)
 return best
rows=[]
for seed in range(160,168):
 b=np.fromfile(p/f'flux_2_{seed}.bin',dtype='<u8').reshape(-1,10).astype(np.int64)
 a=np.array([label(g,r) for g,r in b[:,3:5]]);z=np.array([label(g,r) for g,r in b[:,7:9]])
 mem=(M[:,b[:,5]]&M[:,b[:,9]]).T.copy()
 pre=b[:,0]<256*1024
 n,w,u,v=select(a[pre],z[pre],mem[pre]);assert w>=0
 directions=np.where((a==u)&(z==v),1,np.where((a==v)&(z==u),2,0))
 def counts(idx,center):
  hit=idx&mem[:,center];return np.array([np.sum(hit&(directions==j)) for j in (1,2)],dtype=int)
 cur=w;fixed=np.zeros(2,int);moving=np.zeros(2,int);path=[];shifts=np.zeros((1024,2),int)
 for t in range(256,768,32):
  idx=(b[:,0]>=t*1024)&(b[:,0]<(t+32)*1024)
  fixed+=counts(idx,w);moving+=counts(idx,cur);path.append(cur)
  # Translate the entire frozen causal path as a descriptive spatial null.
  ws=((cur//32+s//32)%32)*32+(cur%32+s%32)%32
  for j in (1,2):shifts[:,j-1]+=mem[idx&(directions==j)][:,ws].sum(0)
  # Choose next center only from the just-observed block, at most one cell per axis.
  opts=sorted({((cur//32+dy)%32)*32+(cur%32+dx)%32 for dy in (-1,0,1) for dx in (-1,0,1)})
  cur=max(opts,key=lambda k:(int(counts(idx,k).min()),int(counts(idx,k).sum()),k==cur,-k))
 # Direct event ancestry graph: weak components of provider->child.
 parent={};depth={}
 def find(i):
  parent.setdefault(i,i)
  while parent[i]!=i:
   parent[i]=parent[parent[i]];i=parent[i]
  return i
 for _,_,don,_,_,_,child,_,_,_ in b:
  d,c=int(don),int(child);assert d<c
  rd,rc=find(d),find(c)
  if rd!=rc:parent[rc]=rd
  depth[c]=depth.get(d,0)+1
 from collections import Counter
 groups=Counter(find(i) for i in list(parent))
 score=int(moving.min());null=shifts.min(1)
 rows.append(dict(seed=seed,discovery=n,window=w,pair=[u,v],fixed=fixed.tolist(),moving=moving.tolist(),path=path,shift_rank=float(np.mean(null>=score)),shift_median=float(np.median(null)),weak_components=len(groups),nodes=len(parent),largest=max(groups.values()),max_chain=max(depth.values())))
print(json.dumps(rows,separators=(',',':')))
