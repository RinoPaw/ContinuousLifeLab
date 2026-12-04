"""Run predeclared experiments, skip only existing budget-matched results."""
import itertools,sys,subprocess,json,concurrent.futures
from pathlib import Path
kind=sys.argv[1];seeds=[int(s) for s in sys.argv[2].split(",")];steps=int(sys.argv[3]);worlds=sys.argv[4].split(",");cases=sys.argv[5].split(",");out=Path(sys.argv[6]);out.mkdir(exist_ok=True)
def run(row):
    w,c,s=row;key=f"{w}_{c if kind=='factor' else 'h'+c}_s{s}";p=out/(key+".json")
    if p.exists() and json.loads(p.read_text())["steps"]==steps:return key+" exists"
    args=[sys.executable,kind+"_credit.py","--world",w,"--seed",str(s),"--steps",str(steps),"--out",str(out),"--case" if kind=="factor" else "--h",c]
    q=subprocess.run(args,capture_output=True,text=True);(out/(key+".log")).write_text(q.stdout+q.stderr)
    if q.returncode:raise RuntimeError(key+" "+q.stderr[-1500:])
    return q.stdout.strip()
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
    for r in ex.map(run,itertools.product(worlds,cases,seeds)):print(r,flush=True)
