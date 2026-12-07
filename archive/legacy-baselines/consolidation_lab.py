"""Finite-state asymmetric consolidation. Task-independent parameter-wise states."""
import argparse,json
from pathlib import Path
import numpy as np
import sparse_lab as sl
from memory_lab import N
KEYS=("X","R","b","A","a")
class Consolidating(sl.Sparse):
    variant="rigid_lock"
    def __init__(self,seed,gain,k):
        super().__init__(seed,gain,k)
        self.omega={k:np.zeros_like(getattr(self,k)) for k in KEYS}
        self.anchor={k:getattr(self,k).copy() for k in KEYS}
        self.eta_plus=.015
        self.eta_minus=.08 if self.variant=="surprise_unlock" else 0.
        self.decay=.002 if self.variant=="uniform_decay" else 0.
        self.alpha=4.;self.elastic=.003;self.anchor_rate=.1
    def learn(self,d,r):
        adv=(r-self.base)/.05;self.base=.98*self.base+.02*r
        score=(*self.grads(d),np.outer(d,self.h),d)
        g=[adv*v for v in score]
        raw=float(np.sqrt(sum(np.sum(v*v) for v in g[:3])));norm=max(1.,raw)
        pos=min(1.,max(0.,adv));neg=min(1.,max(0.,-adv))
        for j,(key,e,pg) in enumerate(zip(KEYS,score,g)):
            w=getattr(self,key);o=self.omega[key];a=self.anchor[key]
            q=np.abs(e)/(.02+np.abs(e))
            o*=1-self.decay
            o+=self.eta_plus*pos*q*(1-o)
            o*=1-self.eta_minus*neg*q
            np.clip(o,0,1,out=o)
            step=self.lr*pg/(norm if j<3 else 1.)
            w+=(step+self.elastic*o*(a-w))/(1+self.alpha*o)
            a+=self.anchor_rate*pos*q*(w-a)/(1+self.alpha*o)
        self.traces.clear()
        return raw
# Preserve sparse_lab run protocol verbatim, save consolidation state at both endpoints.
def run(seed,variant,root):
    import inspect
    Consolidating.variant=variant
    source=inspect.getsource(sl.run)
    source=source.replace("b=Sparse(seed,gain,k)","b=Consolidating(seed,gain,k)")
    source=source.replace("pre=snapshot(b);p1=", "pre=snapshot(b);om_pre={k:v.copy() for k,v in b.omega.items()};an_pre={k:v.copy() for k,v in b.anchor.items()};p1=")
    source=source.replace('res=dict(seed=seed,k=k,','res=dict(variant=b.variant,seed=seed,k=k,')
    source=source.replace('(out/"summary.json").write_text', '''np.savez_compressed(out/"consolidation.npz",**{"pre_omega_"+k:v for k,v in om_pre.items()},**{"post_omega_"+k:v for k,v in b.omega.items()},**{"pre_anchor_"+k:v for k,v in an_pre.items()},**{"post_anchor_"+k:v for k,v in b.anchor.items()})
    res["omega"]={stage:{key:{"mean":float(v.mean()),"max":float(v.max()),"q90":float(np.quantile(v,.9))} for key,v in w.items()} for stage,w in (("pre",om_pre),("post",b.omega))}
    res["X_channel_omega"]={stage:{"A":float(w["X"][:,0:2].mean()),"B":float(w["X"][:,6:8].mean())} for stage,w in (("pre",om_pre),("post",b.omega))}
    res["hyperparameters"]={k:getattr(b,k) for k in ("eta_plus","eta_minus","decay","alpha","elastic","anchor_rate")}
    (out/"summary.json").write_text''')
    scope=dict(vars(sl),Consolidating=Consolidating)
    exec(source,scope)
    scope["run"](seed,32,.9,.05,root/variant)
def main():
    p=argparse.ArgumentParser();p.add_argument("--seed",type=int,default=0);p.add_argument("--variants",default="rigid_lock,uniform_decay,surprise_unlock");p.add_argument("--out",default="consolidation_results");a=p.parse_args()
    for v in a.variants.split(","):run(a.seed,v,Path(a.out))
if __name__=="__main__":main()
