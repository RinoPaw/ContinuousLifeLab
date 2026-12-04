import itertools,sys,json,subprocess,concurrent.futures
from pathlib import Path
from develop_credit import MODES
out=Path(sys.argv[1]);seeds=list(map(int,sys.argv[2].split(",")));steps=int(sys.argv[3]);worlds=sys.argv[4].split(",");out.mkdir(exist_ok=True)
def job(q):
    w,m,s=q;key=f"{w}_{m}_s{s}";p=out/(key+".json")
    if p.exists() and json.loads(p.read_text())["steps"]==steps:return key+" exists"
    r=subprocess.run([sys.executable,"develop_credit.py","--world",w,"--mode",m,"--seed",str(s),"--steps",str(steps),"--out",str(out)],capture_output=True,text=True)
    (out/(key+".log")).write_text(r.stdout+r.stderr)
    if r.returncode:raise RuntimeError(key+" "+r.stderr[-1500:])
    return r.stdout.strip()
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
    for r in ex.map(job,itertools.product(worlds,MODES,seeds)):print(r,flush=True)
