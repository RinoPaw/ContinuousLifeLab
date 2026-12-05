"""Run the preregistered context grid; skip only completed matching runs."""
import itertools,sys,json,subprocess,concurrent.futures
from pathlib import Path
out=Path(sys.argv[1]);out.mkdir(exist_ok=True)
seeds=list(map(int,sys.argv[2].split(",")));steps=int(sys.argv[3]);worlds=sys.argv[4].split(",")
cases=[(m,int(d)) for m,d in (x.split(":") for x in sys.argv[5].split(","))]
def job(q):
    world,(mode,dwell),seed=q;key=f"{world}_{mode}_d{dwell}_s{seed}"
    p=out/(key+".json")
    if p.exists():
        r=json.loads(p.read_text())
        if r["steps"]==steps and r["completed"]==steps and r["failure"] is None:return key+" exists"
    r=subprocess.run([sys.executable,"context_credit.py","--world",world,"--mode",mode,"--dwell",str(dwell),"--seed",str(seed),"--steps",str(steps),"--out",str(out)],capture_output=True,text=True)
    (out/(key+".log")).write_text(r.stdout+r.stderr)
    if r.returncode:raise RuntimeError(key+" "+r.stderr[-2000:])
    return r.stdout.strip()
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    for r in pool.map(job,itertools.product(worlds,cases,seeds)):print(r,flush=True)
