import csv,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
roots=[Path("continual_pilot"),Path("continual_main")]
files=[p for root in roots for p in root.glob("*/summary.json")]
runs=[json.loads(p.read_text()) for p in files]
keys=("A1","A3","A6","B1","B3","B6")
groups={}
for p,r in zip(files,runs):groups.setdefault((r["mode"],r["gain"],r["share"],r["flip"]),[]).append((p,r))
out=Path("continual_report");out.mkdir(exist_ok=True)
summary=[]
for (mode,gain,share,flip),rr in sorted(groups.items()):
    d=dict(mode=mode,gain=gain,share=share,flip=flip,n=len(rr))
    for phase in ("phase1","phase2"):
        for k in keys:d[phase+"_"+k]=float(np.mean([r[phase][k] for _,r in rr]))
    d["revision_success"]=sum(r["revision_steps"] is not None for _,r in rr)
    for k in ("A6","B6"):
        for side in ("pre","post"):d[f"decoder_{side}_{k}"]=float(np.mean([r["decoder"][side][k] for _,r in rr]))
        for swap in ("pre_pre","pre_post","post_pre","post_post"):d[f"swap_{swap}_{k}"]=float(np.mean([r["swaps"][swap][k] for _,r in rr]))
    summary.append(d)
with (out/"summary.csv").open("w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(summary[0]));w.writeheader();w.writerows(summary)
(out/"summary.json").write_text(json.dumps(summary,indent=2))
fig,axs=plt.subplots(2,2,figsize=(10,7),layout="constrained")
for gain,axrow in zip((.9,.5),axs):
    for share,ax in zip((.5,.05),axrow):
        rr=groups[("learned",gain,share,True)]
        series=[]
        for p,r in rr:
            with (p.parent/"probes.csv").open() as f:q=list(csv.DictReader(f))
            series.append(q)
        steps=[int(q["choice"]) for q in series[0]]
        for k in keys:
            m=np.mean([[float(q[k]) for q in v] for v in series],axis=0)
            ax.plot(steps,m,label=k,ls="-" if k[0]=="A" else "--")
        ax.axvline(3000,color="gray",ls=":");ax.set(title=f"gain={gain}, A share={share}",ylim=(-.03,1.03),xlabel="Choice",ylabel="Correct probability")
axs[0,0].legend(ncol=2,fontsize=8)
fig.savefig(out/"revision_retention.png",dpi=160)
print("RUNS",len(runs),"CHOICES",sum(r["choices"] for r in runs))
for d in summary:
    print(d["mode"],d["gain"],d["share"],d["flip"],d["n"],"pre",*[round(d["phase1_"+k],4) for k in keys],"post",*[round(d["phase2_"+k],4) for k in keys],"rev",d["revision_success"],"decode_A6",round(d["decoder_pre_A6"],3),round(d["decoder_post_A6"],3),"swap_A6",*[round(d["swap_"+s+"_A6"],3) for s in ("pre_pre","pre_post","post_pre","post_post")])
