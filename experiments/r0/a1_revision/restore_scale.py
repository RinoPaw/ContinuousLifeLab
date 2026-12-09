import argparse,subprocess,json,hashlib,csv
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
p=argparse.ArgumentParser();p.add_argument("exe",type=Path);p.add_argument("out",type=Path);p.add_argument("--workers",type=int,default=24);a=p.parse_args()
exe=a.exe.resolve();out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
def run(j):
 L,s,w=j;d=out/f"{L}_{s}_{w}";d.mkdir()
 with (d/"run.csv").open("w") as o,(d/"run.err").open("w") as e:subprocess.run([str(exe),str(L),str(s),str(w)],cwd=d,stdout=o,stderr=e,check=True)
 rows=list(csv.DictReader((d/"local.csv").open()));assert len(rows)==258
 for width in (8,16):
  z=[{k:int(v) for k,v in r.items()} for r in rows if int(r["width"])==width]
  for x,y in zip(z,z[1:]):
   assert sum(y[f"v{k}"]-x[f"v{k}"] for k in range(4))==sum((y[k]-x[k])*sign for k,sign in [("activation",1),("relaxation",-1),("assembly",-1),("imports",1),("exports",-1)])
 for r in csv.DictReader((d/"run.csv").open()):assert int(r["energy"])+int(r["heat"])==int(r["e0"])+int(r["feed"])
 hashes={f.name:hashlib.file_digest(f.open("rb"),"sha256").hexdigest() for f in d.iterdir() if f.is_file()}
 (d/"manifest.json").write_text(json.dumps(hashes,indent=2))
 print(*j,"PASS",flush=True);return j,hashes
jobs=[(L,s,w) for L in (32,64,128) for s in range(260900,260908) for w in (0,8,16)]
with ThreadPoolExecutor(max_workers=a.workers) as ex:done=list(ex.map(run,jobs))
(out/"complete.json").write_text(json.dumps(dict(runs=[j for j,h in done],hashes={f"{j[0]}_{j[1]}_{j[2]}":h for j,h in done}),indent=2))
