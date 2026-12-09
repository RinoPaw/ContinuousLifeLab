import argparse,subprocess,json,hashlib
from pathlib import Path
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import numpy as np
N=4096
p=argparse.ArgumentParser();p.add_argument("physics",type=Path);p.add_argument("causal",type=Path);p.add_argument("out",type=Path);p.add_argument("--workers",type=int,default=24);p.add_argument("--smoke",type=Path);a=p.parse_args()
exe=a.physics.resolve();causal=a.causal.resolve();out=a.out.resolve();out.mkdir(exist_ok=False,parents=True)
def launch(bin,args,d):
 d.mkdir(parents=True)
 with (d/"run.csv").open("w") as o,(d/"run.err").open("w") as e:subprocess.run([str(bin),*map(str,args)],cwd=d,stdout=o,stderr=e,check=True)
 hashes={f.name:hashlib.file_digest(f.open("rb"),"sha256").hexdigest() for f in d.iterdir() if f.is_file()}
 (d/"manifest.json").write_text(json.dumps(hashes,indent=2))
def base(j):
 s,arm=j;launch(exe,[64,s,arm,1,2048],out/"sham"/f"64_{s}_{arm}");return j
def labels(d):
 h=np.fromfile(d/"lineage.bin",dtype="<u8").reshape(-1,8).astype(np.int64);e=np.fromfile(d/"events.bin",dtype="<u8").reshape(-1,8).astype(np.int64)
 born=h[h[:,1]!=2];b=h[h[:,1]==1];u=born[:,2];n=int(u.max())+1;r=born[:,7];g=born[:,6];x=r&3;y=4*((r>>3)&3)+((r>>6)&3);z=4*((r>>9)&3)+((r>>12)&3)
 R=np.full(n,-1,dtype=np.int64);R[u]=((g*4+x)*16+np.minimum(y,z))*16+np.maximum(y,z)
 bt=np.full(n,-1);bt[u]=born[:,0];act=e[e[:,1]==0];first=np.full(n,2**62,dtype=np.int64);np.minimum.at(first,act[:,5],act[:,0]);np.minimum.at(first,b[:,4],b[:,0])
 return b,R,act,first
def nominate(j):
 s,arm=j;b,R,act,first=labels(out/"sham"/f"64_{s}_{arm}")
 def window(lo,hi):
  k=b[(b[:,0]>=lo*N)&(b[:,0]<hi*N)];v=act[(act[:,0]>=lo*N)&(act[:,0]<hi*N)];q=np.full(len(R),-1,dtype=np.int64);np.maximum.at(q,v[:,5],v[:,0]);np.maximum.at(q,k[:,4],k[:,0]);k=k[q[k[:,2]]>k[:,0]]
  return Counter((int(x),int(y)) for x,y in zip(R[k[:,4]],R[k[:,2]]) if x<0 or y<0 or (x!=y and x%1024!=y%1024))
 f,g=window(512,1024),window(1024,1536)
 opts=[(min(v,f[y,x]),x,y) for (x,y),v in f.items() if x<y and f[y,x]>0]
 m,A,B=max(opts,default=(0,-1,-1),key=lambda x:(x[0],-x[1],-x[2]))
 k=b[(b[:,0]>=1280*N)&(b[:,0]<1408*N)];u=k[:,2];ac=first[u]<k[:,0]+128*N
 c=[int(np.sum((R[u]==x)&ac)) for x in (A,B)]
 held=min(g[A,B],g[B,A])
 return dict(seed=s,arm=arm,A=A,B=B,discovery=m,held=held,active_baseline=c,qualifies=m>=40 and held>=20 and min(c)>=20)
def branch(j):
 s,arm,A,B,scope=j;d=out/"branches"/f"{s}_{arm}_{A}_{scope}"
 launch(causal,[64,s,arm,1,2048,A,B,scope],d);print("branch",s,arm,A,scope,"PASS",flush=True);return j
if a.smoke:
 src=a.smoke.resolve();row=next(x for x in json.loads((src/"causal_support.json").read_text()) if x["L"]==64 and x["seed"]==261200 and x["arm"]=="N")
 A,B=row["pair"];jobs=[(261200,"N",A,B,k) for k in (0,1)]
 (out/"screen.json").write_text(json.dumps([dict(seed=261200,arm="N",A=A,B=B,selected=True,qualifies=True)],indent=2))
else:
 jobs=[(s,arm) for s in range(261600,261640) for arm in ("N","B")]
 with ThreadPoolExecutor(max_workers=a.workers) as ex:list(ex.map(base,jobs))
 (out/"sham_complete.json").write_text(json.dumps(jobs))
 with ThreadPoolExecutor(max_workers=8) as ex:rows=list(ex.map(nominate,jobs))
 for arm in ("N","B"):
  selected=sorted([r for r in rows if r["arm"]==arm and r["qualifies"]],key=lambda x:x["seed"])[:32]
  for r in rows:
   if r["arm"]==arm:r["selected"]=r in selected
  print(arm,"eligible",sum(r["qualifies"] for r in rows if r["arm"]==arm),"selected",len(selected),flush=True)
 (out/"screen.json").write_text(json.dumps(rows,indent=2))
 jobs=[(r["seed"],r["arm"],x,y,k) for r in rows if r["selected"] for x,y in ((r["A"],r["B"]),(r["B"],r["A"])) for k in (0,1)]
with ThreadPoolExecutor(max_workers=a.workers) as ex:done=list(ex.map(branch,jobs))
(out/"complete.json").write_text(json.dumps(done,indent=2))
