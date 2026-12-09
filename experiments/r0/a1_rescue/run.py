import argparse,subprocess,concurrent.futures,os
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument("native",type=Path);p.add_argument("out",type=Path);p.add_argument("exe",type=Path)
p.add_argument("--workers",type=int,default=4);p.add_argument("--sizes",type=int,nargs="+",default=[32,64,128])
a=p.parse_args();a.native=a.native.resolve();a.out=a.out.resolve();a.exe=a.exe.resolve()
def run(job):
 L,s=job;d=a.out/f"{L}_{s}";d.mkdir(parents=True,exist_ok=True)
 ref=a.native/f"{L}_{s}_0"/f"history_{L}_16_{s}_2_4_1_{1536*L*L}.bin"
 assert ref.is_file()
 if (d/"completed").exists():return L,s,"cached"
 with (d/"run.csv").open("w") as o,(d/"run.err").open("w") as e:
  subprocess.run([str(a.exe),str(L),str(s),"16",str(ref)],cwd=d,stdout=o,stderr=e,check=True)
 (d/"completed").write_text("exit=0\n")
 return L,s,"done"
with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as ex:
 for x in ex.map(run,[(L,s) for L in a.sizes for s in range(260900,260908)]):print(*x,flush=True)
