"""Independent grid; record partial results, never silently overwrite."""
import sys,itertools,subprocess,json,concurrent.futures
from pathlib import Path
from topology_credit import MODES,TOPOS
out=Path(sys.argv[1]);seeds=list(map(int,sys.argv[2].split(",")));steps=int(sys.argv[3]);worlds=sys.argv[4].split(",") if len(sys.argv)>4 else ["polarity","momentum"];out.mkdir(exist_ok=True)
def job(q):
    world,topo,mode,seed=q;key=f"{world}_{topo}_{mode}_s{seed}";p=out/(key+".json")
    if p.exists() and json.loads(p.read_text())["steps"]==steps:return key+" exists"
    r=subprocess.run([sys.executable,"topology_credit.py","--seed",str(seed),"--world",world,"--topo",topo,"--mode",mode,"--steps",str(steps),"--out",str(out)],capture_output=True,text=True)
    (out/(key+".log")).write_text(r.stdout+r.stderr)
    if r.returncode:raise RuntimeError(key+" "+r.stderr[-1000:])
    return r.stdout.strip()
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
    for result in ex.map(job,itertools.product(worlds,TOPOS,MODES,seeds)):print(result,flush=True)
