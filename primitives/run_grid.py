import sys,itertools,subprocess,json,concurrent.futures
from pathlib import Path
split=sys.argv[1];seeds=list(map(int,sys.argv[2].split(',')));steps=int(sys.argv[3]);out=Path(split);out.mkdir(exist_ok=True)
def job(args):
    w,m,s=args;key=f'{w}_{m}_s{s}';p=out/(key+'.json')
    if p.exists() and json.loads(p.read_text())['steps']==steps:return key+' exists'
    r=subprocess.run([sys.executable,'online_credit.py','--world',w,'--mode',m,'--seed',str(s),'--steps',str(steps),'--out',str(out)],capture_output=True,text=True)
    (out/(key+'.log')).write_text(r.stdout+r.stderr)
    if r.returncode:(out/(key+'.failure')).write_text(str(r.returncode)+'\n'+r.stdout+r.stderr)
    return r.stdout.strip() if r.returncode==0 else key+' FAILED '+r.stderr[-500:]
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e:
    for r in e.map(job,itertools.product(['polarity','momentum'],['local','rtrl','bptt8','smooth'],seeds)):print(r,flush=True)
