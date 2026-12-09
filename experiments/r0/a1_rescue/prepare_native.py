import argparse,subprocess,concurrent.futures
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument("out",type=Path);p.add_argument("exe",type=Path);p.add_argument("--workers",type=int,default=4);p.add_argument("--include-width8",action="store_true")
a=p.parse_args();a.out=a.out.resolve();a.exe=a.exe.resolve()
def run(job):
 L,s,w=job;d=a.out/f"{L}_{s}_{w}";d.mkdir(parents=True,exist_ok=True)
 if (d/"completed").exists():return L,s,w,"cached"
 with (d/"run.csv").open("w") as o,(d/"run.err").open("w") as e:
  subprocess.run([str(a.exe),str(L),str(s),str(w)],cwd=d,stdout=o,stderr=e,check=True)
 (d/"completed").write_text("exit=0\n")
 return L,s,w,"done"
with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as ex:
 for x in ex.map(run,[(L,s,w) for L in (32,64,128) for s in range(260900,260908) for w in ((0,8,16) if a.include_width8 else (0,16))]):print(*x,flush=True)
