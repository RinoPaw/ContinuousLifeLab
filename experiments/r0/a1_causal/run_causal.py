import argparse,subprocess,json,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
p=argparse.ArgumentParser();p.add_argument("exe",type=Path);p.add_argument("pilot",type=Path);p.add_argument("out",type=Path);p.add_argument("--workers",type=int,default=24);p.add_argument("--smoke",action="store_true");a=p.parse_args()
exe=a.exe.resolve();base=a.pilot.resolve();out=a.out.resolve();out.mkdir(exist_ok=False,parents=True)
rows=[r for r in json.loads((base/"causal_support.json").read_text()) if r["L"]==64 and r["recurrence"]];assert len(rows)==24
jobs=[(r["seed"],r["arm"],r["pair"][k],r["pair"][1-k]) for r in rows for k in (0,1)]
if a.smoke:jobs=jobs[:2]
def run(job):
 s,arm,A,B=job;d=out/f"{s}_{arm}_{A}";d.mkdir()
 args=[str(exe),"64",str(s),arm,str(base/f"64_{s+100}_M"/"mask.bin") if arm=="P" else "1","2048",str(A),str(B)]
 with (d/"run.csv").open("w") as o,(d/"run.err").open("w") as e:subprocess.run(args,cwd=d,stdout=o,stderr=e,check=True)
 hashes={f.name:hashlib.file_digest(f.open("rb"),"sha256").hexdigest() for f in d.iterdir() if f.is_file()}
 (d/"manifest.json").write_text(json.dumps(hashes,indent=2))
 print(*job,"PASS",flush=True);return job
with ThreadPoolExecutor(max_workers=a.workers) as ex:done=list(ex.map(run,jobs))
(out/"complete.json").write_text(json.dumps(done,indent=2))
