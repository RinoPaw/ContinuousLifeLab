"""Frozen inference swaps. No retraining, same evaluation starts."""
from pathlib import Path
import csv,json
import numpy as np
from identify_core import Latent,probe
rows=[]
for p in sorted(Path("identify_validation").glob("gate_*.json")):
    r=json.loads(p.read_text())
    with np.load(p.with_suffix(".npz")) as f:
        b=Latent(r["seed"],"gate",r["inference"])
        b.W=f["W"];b.U=f["U"];b.C=f["C"]
    for inf in ("settle","project","clamp"):
        b.inference=inf
        q=probe(b,r["seed"])
        rows.append(dict(seed=r["seed"],train=r["inference"],test=inf,visibility=r["visibility"],**q))
out=Path("identify_report")
with (out/"inference_swaps.csv").open("w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
for train in ("settle","project","clamp","clamp_adam"):
    for test in ("settle","project","clamp"):
        rr=[r for r in rows if r["train"]==train and r["test"]==test and r["visibility"]=="masked"]
        print(train,test,"mse2",round(np.mean([r["mse2"] for r in rr]),5),"mse8",round(np.mean([r["mse8"] for r in rr]),5),"regret",round(np.mean([r["plan_regret"] for r in rr]),5))
