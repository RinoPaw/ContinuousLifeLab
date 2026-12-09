import argparse,subprocess,json,hashlib,csv
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
p=argparse.ArgumentParser();p.add_argument("exe",type=Path);p.add_argument("pilot",type=Path);p.add_argument("out",type=Path);p.add_argument("--workers",type=int,default=24);a=p.parse_args()
exe=a.exe.resolve();pilot=a.pilot.resolve();out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
def masks(d,L):
 N=L*L;h=np.fromfile(d/"lineage.bin",dtype="<u8").reshape(-1,8);occ=np.zeros(N,dtype=np.uint8);i=0
 while i<len(h) and h[i,1]==0:occ[int(h[i,3])]=1;i+=1
 q=np.empty((2048,L,L),dtype=np.uint8)
 for t in range(2048):
  while i<len(h) and int(h[i,0])<t*N:
   occ[int(h[i,3])]=int(h[i,1]==1);i+=1
  q[t]=occ.reshape(L,L)
 return q
def prepare(j):
 L,s=j;q=masks(pilot/f"{L}_{s}_B",L);shift=np.roll(q,(L//2,L//2),axis=(1,2));assert np.array_equal(q.sum((1,2)),shift.sum((1,2)))
 for arm,z in (("PA",q),("PS",shift)):
  d=out/f"{L}_{s}_{arm}";d.mkdir();z.tofile(d/"mask.bin")
 return j
def run(j):
 L,s,arm=j;d=out/f"{L}_{s}_{arm}"
 with (d/"run.csv").open("w") as o,(d/"run.err").open("w") as e:subprocess.run([str(exe),str(L),str(s),"P",str(d/"mask.bin"),"2048"],cwd=d,stdout=o,stderr=e,check=True)
 q=masks(d,L);z=np.fromfile(d/"mask.bin",dtype=np.uint8).reshape(q.shape)
 align=float(np.mean((q*z).mean((1,2))-q.mean((1,2))*z.mean((1,2))))
 rows=[{k:int(v) for k,v in r.items()} for r in csv.DictReader((d/"metrics.csv").open())];b,e=rows[96],rows[-1]
 for r in rows:assert r["binds"]==r["releases"]+r["forced"]+r["brelax"]+r["bound"]
 for r in csv.DictReader((d/"run.csv").open()):assert int(r["energy"])+int(r["heat"])==int(r["e0"])+int(r["feed"])
 hashes={f.name:hashlib.file_digest(f.open("rb"),"sha256").hexdigest() for f in d.iterdir() if f.is_file()};(d/"manifest.json").write_text(json.dumps(hashes,indent=2))
 print(*j,"PASS",flush=True);return dict(L=L,seed=s,arm=arm,alignment=align,birth=e["birth"]-b["birth"],feed=e["feed"]-b["feed"],stock=float(np.mean([(x["mobile"]+x["bound"])/(L*L) for x in rows[96:]])),binds=e["binds"]-b["binds"],bound_used=e["usedbound"]-b["usedbound"])
pairs=[(L,s) for L in (32,64) for s in range(261200,261208)]
with ThreadPoolExecutor(max_workers=a.workers) as ex:list(ex.map(prepare,pairs));rows=list(ex.map(run,[(L,s,arm) for L,s in pairs for arm in ("PA","PS")]))
(out/"mask_results.json").write_text(json.dumps(rows,indent=2))
for L in (32,64):
 for arm in ("PA","PS"):
  z=[r for r in rows if r["L"]==L and r["arm"]==arm];print(L,arm,json.dumps({k:float(np.mean([r[k] for r in z])) for k in ("alignment","birth","feed","stock","binds","bound_used")}))
