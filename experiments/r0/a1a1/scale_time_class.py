import pathlib,json,numpy as np
import sys
p=pathlib.Path(sys.argv[1])
def cls(g,r,kind):
 a=int(r)&3;b=4*((int(r)>>3)&3)+((int(r)>>6)&3);c=4*((int(r)>>9)&3)+((int(r)>>12)&3)
 return {'full':int(g)*1024+a*256+min(b,c)*16+max(b,c),'signature':a*256+min(b,c)*16+max(b,c),'species':int(g)}[kind]
def best(a,z,mem):
 pairs={}
 for i,(u,v) in enumerate(zip(a,z)):
  if u!=v:pairs.setdefault((int(u),int(v)),[]).append(i)
 candidates=sorted([(min(len(ids),len(pairs[v,u])),u,v) for (u,v),ids in pairs.items() if u<v and (v,u) in pairs],reverse=True)
 m=0;win=-1;pair=[]
 for n,u,v in candidates:
  if n<=m:break
  x=np.minimum(mem[pairs[u,v]].sum(0),mem[pairs[v,u]].sum(0));i=int(x.argmax())
  if x[i]>m:m=int(x[i]);win=i;pair=[u,v]
 return m,win,pair
sites=np.arange(1024)
M=((sites[None,:]//32-sites[:,None]//32)%32<8)&((sites[None,:]%32-sites[:,None]%32)%32<8)
rows=[];ds=[];ls=[]
for seed in range(160,168):
 b=np.fromfile(p/f'flux_2_{seed}.bin',dtype='<u8').reshape(-1,10).astype(np.int64)
 d=np.abs(np.stack([b[:,5]//32-b[:,9]//32,b[:,5]%32-b[:,9]%32],axis=1));d=np.minimum(d,32-d)
 dist=np.sqrt((d*d).sum(1));lag=(b[:,0]-b[:,1])/1024
 ds.extend(dist.tolist());ls.extend(lag.tolist())
 mem=(M[:,b[:,5]]&M[:,b[:,9]]).T.copy()
 for kind in ('full','signature','species'):
  a=np.array([cls(g,r,kind) for g,r in b[:,3:5]]);z=np.array([cls(g,r,kind) for g,r in b[:,7:9]])
  for t in (128,256,512,768):
   ok=b[:,0]<t*1024
   m,w,pair=best(a[ok],z[ok],mem[ok]);rows.append(dict(seed=seed,kind=kind,t=t,max=m,window=w,pair=pair))
def stats(x):return dict(n=len(x),mean=float(np.mean(x)),rms=float(np.sqrt(np.mean(np.square(x)))),q=np.quantile(x,[.1,.25,.5,.75,.9,.95,.99]).tolist())
print(json.dumps(dict(distance=stats(ds),lag_sweeps=stats(ls),fraction_dist_le4=float(np.mean(np.array(ds)<=4)),rows=rows),separators=(',',':')))
