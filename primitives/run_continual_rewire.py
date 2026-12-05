"""Launch matched world/seed jobs with shared warmup in each job."""
import itertools,sys,subprocess,concurrent.futures
from pathlib import Path
out=Path(sys.argv[1]);out.mkdir(exist_ok=True);seeds=list(map(int,sys.argv[2].split(",")));worlds=sys.argv[3].split(",")
def job(q):
    w,s=q
    r=subprocess.run([sys.executable,"continual_rewire.py","--world",w,"--seed",str(s),"--out",str(out)],capture_output=True,text=True)
    (out/f"{w}_s{s}.log").write_text(r.stdout+r.stderr)
    if r.returncode:raise RuntimeError(r.stderr[-2000:])
    return r.stdout.strip()
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
    for r in ex.map(job,itertools.product(worlds,seeds)):print(r,flush=True)
