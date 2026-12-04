"""Run a predeclared seed grid. Never overwrite completed matching runs."""
import sys,itertools,subprocess,json,concurrent.futures
from pathlib import Path
from compressed_credit import MODES
out=Path(sys.argv[1]);seeds=list(map(int,sys.argv[2].split(",")));steps=int(sys.argv[3]);worlds=sys.argv[4].split(",") if len(sys.argv)>4 else ["polarity","momentum"]
out.mkdir(exist_ok=True)
def job(item):
    world,mode,seed=item;key=f"{world}_{mode}_s{seed}";p=out/(key+".json")
    if p.exists() and json.loads(p.read_text())["steps"]==steps:return key+" exists"
    cmd=[sys.executable,"compressed_credit.py","--seed",str(seed),"--world",world,"--mode",mode,"--steps",str(steps),"--out",str(out)]
    r=subprocess.run(cmd,capture_output=True,text=True)
    (out/(key+".log")).write_text(r.stdout+r.stderr)
    if r.returncode:raise RuntimeError(key+" "+r.stderr[-1000:])
    return r.stdout.strip()
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    for result in pool.map(job,itertools.product(worlds,MODES,seeds)):print(result,flush=True)
