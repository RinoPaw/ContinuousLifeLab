import argparse,subprocess,json,hashlib,os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
p=argparse.ArgumentParser();p.add_argument("exe",type=Path);p.add_argument("out",type=Path);p.add_argument("--workers",type=int,default=24);p.add_argument("--smoke",action="store_true")
a=p.parse_args();exe=a.exe.resolve();out=a.out.resolve();out.mkdir(exist_ok=False,parents=True)
H=64 if a.smoke else 2048
sizes=[32] if a.smoke else [32,64];seeds=[261200] if a.smoke else list(range(261200,261208))
def run(job):
 L,s,arm=job;d=out/f"{L}_{s}_{arm}";d.mkdir()
 args=[str(exe),str(L),str(s),arm,str(out/f"{L}_{s+100}_M"/"mask.bin") if arm=="P" else "1",str(H)]
 with (d/"run.csv").open("w") as o,(d/"run.err").open("w") as e:subprocess.run(args,cwd=d,stdout=o,stderr=e,check=True)
 if arm=="M":assert (d/"mask.bin").stat().st_size==L*L*H
 hashes={f.name:hashlib.file_digest(f.open("rb"),"sha256").hexdigest() for f in d.iterdir() if f.is_file()}
 (d/"manifest.json").write_text(json.dumps(hashes,indent=2))
 print(L,s,arm,"PASS",flush=True);return list(job)
with ThreadPoolExecutor(max_workers=a.workers) as pool:
 masks=list(pool.map(run,[(L,s+100,"M") for L in sizes for s in seeds]))
 runs=list(pool.map(run,[(L,s,arm) for L in sizes for s in seeds for arm in ("N","P","B","R","BR")]))
(out/"complete.json").write_text(json.dumps({"masks":masks,"runs":runs,"sweeps":H},indent=2))
