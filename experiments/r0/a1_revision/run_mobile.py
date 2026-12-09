import argparse,subprocess,json,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
p=argparse.ArgumentParser();p.add_argument("exe",type=Path);p.add_argument("out",type=Path);p.add_argument("--workers",type=int,default=24);p.add_argument("--smoke",action="store_true");a=p.parse_args()
exe=a.exe.resolve();out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
jobs=[(L,s,arm) for L in ([32] if a.smoke else [32,64]) for s in ([261400] if a.smoke else range(261400,261408)) for arm in ("N","NM","B","BM")]
if a.smoke:jobs.extend([(32,261400,"NM0"),(32,261400,"BM0")])
def run(j):
 L,s,arm=j;d=out/f"{L}_{s}_{arm}";d.mkdir();args=[str(exe),str(L),str(s),arm.rstrip("0"),"0" if arm.endswith("0") else ".01","64" if a.smoke else "2048"]
 with (d/"run.csv").open("w") as o,(d/"run.err").open("w") as e:subprocess.run(args,cwd=d,stdout=o,stderr=e,check=True)
 hashes={f.name:hashlib.file_digest(f.open("rb"),"sha256").hexdigest() for f in d.iterdir() if f.is_file()};(d/"manifest.json").write_text(json.dumps(hashes,indent=2))
 print(*j,"PASS",flush=True);return j
with ThreadPoolExecutor(max_workers=a.workers) as ex:done=list(ex.map(run,jobs))
(out/"complete.json").write_text(json.dumps(done,indent=2))
if a.smoke:
 for x,y in [("N","NM0"),("B","BM0")]:
  n=out/f"32_261400_{x}";m=out/f"32_261400_{y}"
  f=[z for z in n.iterdir() if z.suffix in (".bin",".bound",".edges") or z.name in ("local.csv","metrics.csv")]
  assert all((m/z.name).read_bytes()==z.read_bytes() for z in f)
  print("zero mobility regression",x,len(f))
