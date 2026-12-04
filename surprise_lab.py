"""Multiscale reward-change detector inspired by Iigaya (2016), not a replication.
All detector thresholds are fixed before viewing outcomes. No task labels in learner.
"""
from pathlib import Path
import argparse,csv,json,inspect
import numpy as np
import sparse_lab as sl
from consolidation_lab import Consolidating,KEYS
class Detector:
    def __init__(self):
        self.rates=np.array([.2,.04,.008])
        self.values=np.full(3,.5)
        self.pairs=[(0,1),(0,2),(1,2)]
        self.expected=np.full(3,.05)
        self.t=0
    def step(self,r):
        self.t+=1
        self.values+=self.rates*(r-self.values)
        # Signed deterioration only, as in the loss-sensitive mode in the paper.
        gaps=np.array([self.values[j]-self.values[i] for i,j in self.pairs])
        ratios=gaps/(self.expected+.01)
        active=bool(self.t>200 and np.any(ratios>3.))
        self.expected+=np.array([self.rates[j] for i,j in self.pairs])*(np.abs(gaps)-self.expected)
        return active,float(ratios.max())
class Gated(Consolidating):
    variant="surprise_unlock"
    def __init__(self,seed,gain,k):
        super().__init__(seed,gain,k)
        self.detector=Detector();self.alert=False;self.strength=0.
    def learn(self,d,r):
        # Affine transform of actual physiological reward; no correctness label.
        self.alert,self.strength=self.detector.step(float(np.clip(1+r/.49,0,1)))
        self.eta_minus=.08 if self.alert else 0.
        return super().learn(d,r)
def synthetic(root):
    u=np.array([np.random.default_rng(np.random.SeedSequence([seed,999])).random(2000) for seed in range(100)])
    out=[]
    for mode in ("stationary","persistent_drop","single_failure","brief_drop","identical_rewards_other_cause"):
        p=np.full(2000,.8)
        if mode in ("persistent_drop","identical_rewards_other_cause"):p[1000:]=.2
        elif mode=="brief_drop":p[1000:1020]=.2
        r=(u<p).astype(float)
        if mode=="single_failure":r[:,1000]=0.
        rates=np.array([.2,.04,.008]);v=np.full((100,3),.5);e=np.full((100,3),.05)
        a=np.zeros((100,2000),bool)
        for t in range(2000):
            v+=rates*(r[:,t,None]-v)
            gaps=v[:,[1,2,2]]-v[:,[0,0,1]]
            a[:,t]=(t>=200)&np.any(gaps/(e+.01)>3,axis=1)
            e+=rates[[1,2,2]]*(np.abs(gaps)-e)
        early=a[:,1000:1100];hit=early.any(axis=1)
        out.append(dict(mode=mode,n=100,detection_rate=float(hit.mean()),median_delay=float(np.median(early[hit].argmax(axis=1))) if hit.any() else None,pre_alert=float(a[:,500:1000].mean()),early_alert=float(early.mean()),late_alert=float(a[:,1500:].mean())))
    (root/"synthetic.json").write_text(json.dumps(out,indent=2));print("SYNTHETIC",json.dumps(out),flush=True)
def offline(root):
    rows=[]
    for p in sorted(Path("continual_main").glob("learned_g0.9_A0.05_flip*_s*/choices.csv")):
        with p.open() as f:raw=list(csv.DictReader(f))
        r=np.array([float(x["reward"]) for x in raw]);d=Detector();a=np.array([d.step(float(np.clip(1+x/.49,0,1)))[0] for x in r])
        ix=np.flatnonzero(a[3000:3200])
        rows.append(dict(run=p.parent.name,pre_alert=float(a[2000:3000].mean()),early_alert=float(a[3000:3200].mean()),late_alert=float(a[5000:].mean()),first_alert=int(ix[0]) if len(ix) else None))
    (root/"offline.json").write_text(json.dumps(rows,indent=2));print("OFFLINE",json.dumps(rows),flush=True)
def train(seed,root):
    source=inspect.getsource(sl.run)
    source=source.replace("b=Sparse(seed,gain,k)","b=Gated(seed,gain,k)")
    source=source.replace("raw_core_grad=norm,","raw_core_grad=norm,alert=int(b.alert),surprise_ratio=b.strength,")
    source=source.replace('(out/"summary.json").write_text', '''res["alert_fraction"]=[float(np.mean([r["alert"] for r in rows[lo:hi]])) for lo,hi in ((2000,3000),(3000,3200),(3200,6000))]
    res["first_alert"]=next((r["choice"]-3001 for r in rows[3000:3200] if r["alert"]),None)
    np.savez_compressed(out/"consolidation_final.npz",**{"omega_"+k:v for k,v in b.omega.items()},**{"anchor_"+k:v for k,v in b.anchor.items()})
    (out/"summary.json").write_text''')
    scope=dict(vars(sl),Gated=Gated)
    exec(source,scope);scope["run"](seed,32,.9,.05,root/"gated")
def main():
    p=argparse.ArgumentParser();p.add_argument("--seed",type=int);a=p.parse_args()
    root=Path("surprise_results");root.mkdir(exist_ok=True)
    if a.seed is None:synthetic(root);offline(root)
    else:train(a.seed,root)
if __name__=="__main__":main()
