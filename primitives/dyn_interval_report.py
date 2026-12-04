import json,csv
from pathlib import Path
import numpy as np
from dyn_interval import forward,N
root=Path(".")
rows=[]
for folder in ("dyn_interval_pilot","dyn_interval_validation"):
    for p in sorted((root/folder).glob("*.json")):
        r=json.loads(p.read_text())
        if "seed" not in r:continue
        with np.load(p.with_suffix(".npz")) as f:w=[f[k] for k in ("X","R","b","A","a")]
        phase=np.linspace(-np.pi,np.pi,32,endpoint=False)
        for period in (5,10,6,8,15,20):
            t=np.arange(4*period+300);y=np.sin(2*np.pi*t[:,None]/period+phase)
            x=y.copy();x[4*period:]=0.
            h,raw,pred=forward(w,x)
            late=pred[-200:];center=late-late.mean(axis=0)
            power=(abs(np.fft.rfft(center,axis=0))**2).mean(axis=1);power[0]=0
            peak=int(power.argmax())
            rms=float(np.sqrt(np.mean(center**2)))
            freq=peak/200 if rms>.05 else None
            q=r["final"][str(period)]
            rows.append(dict(split=folder,seed=r["seed"],mode=r["mode"],rho=r["rho"],period=period,**q,
                freq=freq,osc_rms=rms,core_change=r["core_change"],spectral_radius=r["spectral_radius"],train_state_updates=r["train_state_updates"]))
out=Path("dyn_interval_report");out.mkdir(exist_ok=True)
with (out/"details.csv").open("w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
agg=[]
for folder in ("dyn_interval_pilot","dyn_interval_validation"):
    for rho in (.5,.95):
        for mode in ("reservoir","bptt","eligibility"):
            rr=[r for r in rows if r["split"]==folder and r["rho"]==rho and r["mode"]==mode]
            q=dict(split=folder,rho=rho,mode=mode,n=len(rr)//6)
            for period in (5,10,6,8,15,20):
                pp=[r for r in rr if r["period"]==period]
                for k in ("silent_mse","last_mse","reset_mse","osc_rms"):
                    q[f"p{period}_{k}"]=float(np.mean([r[k] for r in pp]))
                q[f"p{period}_freqs"]=[r["freq"] for r in pp]
            q["train_state_updates"]=sum(r["train_state_updates"] for r in rr if r["period"]==5)
            q["core_change"]=float(np.mean([r["core_change"] for r in rr if r["period"]==5]))
            q["spectral_radius"]=float(np.mean([r["spectral_radius"] for r in rr if r["period"]==5]))
            agg.append(q)
(out/"summary.json").write_text(json.dumps(agg,indent=2))
print("RUNS",len(rows)//6,"TICKS",sum(r["train_state_updates"] for r in rows if r["period"]==5))
for r in agg:
    if r["split"]=="dyn_interval_validation":
        print(r["mode"],r["rho"],"n",r["n"],"MSE",*[round(r[f"p{p}_silent_mse"],4) for p in (5,10,6,8,15,20)],"RESET",round(r["p5_reset_mse"],4),round(r["p10_reset_mse"],4),"last",round(r["p5_last_mse"],4),round(r["p10_last_mse"],4),"freq5",r["p5_freqs"],"freq10",r["p10_freqs"],"rho",round(r["spectral_radius"],4))
