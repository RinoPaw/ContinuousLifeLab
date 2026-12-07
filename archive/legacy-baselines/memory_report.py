import json,csv
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
roots=["memory_pilot","memory_validation","memory_weak_init"]
runs=[json.loads(p.read_text()) for r in roots for p in Path(r).glob("*/summary.json")]
out=Path("memory_report");out.mkdir(exist_ok=True)
groups=[]
for gain in (.9,.5):
    for mode in ("stateless","fixed","learned","oracle"):
        rr=[r for r in runs if r["gain"]==gain and r["mode"]==mode]
        if not rr:continue
        row={"gain":gain,"mode":mode,"seeds":len(rr),"tail_accuracy":float(np.mean([r["tail_accuracy"] for r in rr])),"tail_sd":float(np.std([r["tail_accuracy"] for r in rr]))}
        for j,lag in enumerate((1,3,6)):
            x=[r["probe"][j]["correct_probability"] for r in rr]
            row[f"lag{lag}"]=float(np.mean(x));row[f"lag{lag}_sd"]=float(np.std(x))
            row[f"erased{lag}"]=float(np.mean([r["probe"][j]["zero_memory_probability"] for r in rr]))
        groups.append(row)
with (out/"summary.csv").open("w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(groups[0]));w.writeheader();w.writerows(groups)
fig,ax=plt.subplots(figsize=(8,4.5),layout="constrained")
for r in groups:
    if r["gain"]==.9:
        ax.errorbar([1,3,6],[r[f"lag{i}"]*100 for i in (1,3,6)],yerr=[r[f"lag{i}_sd"]*100 for i in (1,3,6)],marker="o",label=r["mode"])
ax.set(xlabel="Delay (ticks)",ylabel="Correct action probability (%)",xticks=[1,3,6],ylim=(40,104));ax.axhline(50,color="gray",ls="--");ax.legend()
fig.savefig(out/"memory_probe.png",dpi=160)
print(json.dumps(groups))
