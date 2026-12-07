import sys,csv,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from continuous_life.schedule import *
root=Path(__file__).resolve().parent
selection=json.loads((root/'selection.json').read_text())
assert hashlib.sha256(Path('continuous_life/schedule.py').read_bytes()).hexdigest()==selection['source_sha256']
tau,lag=map(int,sys.argv[1:3]);out=Path(sys.argv[3]);out.mkdir(parents=True,exist_ok=False)
ref.N=N
rows=[]
for seed in range(4702,4710):
    for arm in (('cyclic','oracle','zero') if tau==300 else ('cyclic',)):
        trace=run_schedule(seed,tau,lag,selection['candidate']) if arm=='cyclic' else run(seed,tau,lag,arm)
        m=ledger(trace,seed,tau,lag)
        p=out/f'{tau}_{lag}_{seed}_{arm}.npz'
        np.savez_compressed(p,trace=trace,columns=COLS)
        rows.append(dict(tau=tau,lag=lag,seed=seed,arm=arm,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),**m))
        with (out/'runs.csv').open('w') as f:
            w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
        print(tau,lag,seed,arm,m['steps'],m['late_net'],flush=True)
print("DONE",len(rows),flush=True)
