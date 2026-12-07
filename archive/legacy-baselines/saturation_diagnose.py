"""Offline interventions on the twelve saved saturation runs. No training."""
import csv,json
from pathlib import Path
import numpy as np
from memory_lab import Brain,N
from continual_lab import obs,restore,probe

ROOT=Path("saturation_results")
OUT=Path("saturation_diagnostics")
OUT.mkdir(exist_ok=True)
KEYS=("X","R","b","A","a")
def load(p):
    with np.load(p) as f:return {k:f[k].copy() for k in KEYS}
def mixed(core,head):
    return {**{k:core[k] for k in ("X","R","b")},**{k:head[k] for k in ("A","a")}}
def batch_states(b,r,fam,lag,n):
    starts=[];hs=[];noise=[]
    for i in range(n):
        starts.append(r.normal(0,.1,N));hs.append(r.uniform(.48,.62))
        noise.append(r.normal(0,.15,(lag+1,2)))
    z=np.repeat(np.array(starts)[:,None,:],2,axis=1)
    noise=np.array(noise)
    for k in range(lag+1):
        x=np.zeros((n,2,12));x[:,:,2]=k==lag;x[:,:,3]=np.array(hs)[:,None]
        x[:,:,4:6]=noise[:,k,None,:]
        if k==0:
            x[:,0,(0,1,6,7)[fam*2]]=1.
            x[:,1,(0,1,6,7)[fam*2+1]]=1.
        z=np.tanh(x@b.X.T+z@b.R.T+b.b)
    return z
def states(b,p,seed,fam,lag,n=512):
    restore(b,p)
    return batch_states(b,np.random.default_rng(np.random.SeedSequence([seed,1701,fam,lag])),fam,lag,n)
def probe(b,seed,flip,n=192):
    r=np.random.default_rng(np.random.SeedSequence([seed,811]))
    out={}
    for fam in (0,1):
        for lag in (1,3,6):
            h=batch_states(b,r,fam,lag,n)
            logits=h@b.A.T+b.a
            e=np.exp(logits-logits.max(axis=-1,keepdims=True));p=e/e.sum(axis=-1,keepdims=True)
            out[f"{'AB'[fam]}{lag}"]=float((p[:,0,fam*flip].mean()+p[:,1,1^(fam*flip)].mean())/2)
    return out
def fit(h):
    x=h.reshape(-1,N);x=np.c_[x,np.ones(len(x))]
    y=np.tile([-1.,1.],len(h))
    return np.linalg.solve(x.T@x+.001*np.eye(N+1),x.T@y)
def acc(h,w):
    x=h.reshape(-1,N);x=np.c_[x,np.ones(len(x))]
    return float(np.mean((x@w>0)==np.tile([False,True],len(h))))
def direction(h):
    return (h[:,1]-h[:,0]).mean(0)
def cosine(x,y):
    return float(x@y/max(1e-15,np.linalg.norm(x)*np.linalg.norm(y)))
def measure(b,pre,post,seed,fam,lag):
    hp=states(b,pre,seed,fam,lag);hq=states(b,post,seed,fam,lag)
    wp=fit(hp[:256]);wq=fit(hq[:256])
    a=hp[256:];z=hq[256:]
    da=direction(a);dz=direction(z)
    # Probe separability under added hidden-state noise, same noise across cores.
    r=np.random.default_rng(np.random.SeedSequence([seed,1702,fam,lag]))
    noise=r.normal(0,1,z.shape)
    result=dict(decode_pre=acc(a,wp),decode_post=acc(z,wq),
        decode_pre_to_post=acc(z,wp),decode_post_to_pre=acc(a,wq),
        pre_sep=float(np.linalg.norm(da)),post_sep=float(np.linalg.norm(dz)),
        direction_cos=cosine(da,dz),
        pre_head_projection=float((pre["A"][1]-pre["A"][0])@da),
        post_head_projection=float((post["A"][1]-post["A"][0])@dz),
        old_head_on_new=float((pre["A"][1]-pre["A"][0])@dz))
    for scale in (.01,.05,.1):
        result[f"pre_noise_{scale}"]=acc(a+scale*noise,wp)
        result[f"post_noise_{scale}"]=acc(z+scale*noise,wq)
    return result
def run():
    rows=[];raw=[]
    for p in sorted(ROOT.glob("*/summary.json")):
        s=json.loads(p.read_text());seed=s["seed"];variant=s["variant"]
        pre=load(p.parent/"pre.npz");post=load(p.parent/"post.npz")
        b=Brain(seed,"learned",.9,.03)
        swaps={}
        configs={"pre_pre":mixed(pre,pre),"pre_post":mixed(pre,post),
          "post_pre":mixed(post,pre),"post_post":mixed(post,post),
          "post_R_old":{**post,"R":pre["R"]},
          "post_Xb_old":{**post,"X":pre["X"],"b":pre["b"]},
          "pre_R_new":{**pre,"R":post["R"]}}
        for name,w in configs.items():
            restore(b,w);swaps[name]=probe(b,seed,1,n=192)
        assert max(abs(swaps["post_post"][k]-s["post"][k]) for k in s["post"])<1e-10
        d={}
        for fam in (0,1):
            for lag in (1,3,6):
                k=f"{'AB'[fam]}{lag}";d[k]=measure(b,pre,post,seed,fam,lag)
                rows.append(dict(variant=variant,seed=seed,task=k,**{name:val[k] for name,val in swaps.items()},**d[k]))
        raw.append(dict(variant=variant,seed=seed,swaps=swaps,measure=d))
        print(variant,seed,"A6",*[round(swaps[k]["A6"],4) for k in ("pre_pre","pre_post","post_pre","post_post","post_R_old","post_Xb_old","pre_R_new")],"decode",*[round(d["A6"][k],4) for k in ("decode_pre","decode_post","decode_pre_to_post","direction_cos","pre_sep","post_sep")],flush=True)
    with (OUT/"details.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    (OUT/"details.json").write_text(json.dumps(raw,indent=2))
    summary=[]
    for variant in sorted(set(r["variant"] for r in rows)):
        for task in ("A1","A3","A6","B1","B3","B6"):
            rr=[r for r in rows if r["variant"]==variant and r["task"]==task]
            summary.append(dict(variant=variant,task=task,n=len(rr),**{k:float(np.mean([r[k] for r in rr])) for k in rr[0] if k not in ("variant","seed","task")}))
    with (OUT/"summary.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(summary[0]));w.writeheader();w.writerows(summary)
    print("A6 aggregate")
    for r in summary:
        if r["task"]=="A6":print(r["variant"],{k:round(v,4) for k,v in r.items() if k not in ("variant","task","n")})
if __name__=="__main__":run()
