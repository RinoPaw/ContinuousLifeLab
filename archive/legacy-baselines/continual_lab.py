"""Two-family continual learning, building on memory_lab.py."""
import argparse,csv,json,time
from pathlib import Path
import numpy as np
from memory_lab import Brain,N,BASE,TARGET
def obs(fam,cue,decision,H,noise):
    x=np.zeros(12)
    if cue is not None:x[(0,1,6,7)[fam*2+cue]]=1.
    x[2]=decision;x[3]=H;x[4:6]=noise
    return x
def snapshot(b):
    return {k:getattr(b,k).copy() for k in ("X","R","b","A","a")}
def restore(b,p):
    for k,v in p.items():setattr(b,k,v.copy())
def probe(b,seed,flip,n=96):
    rng=np.random.default_rng(np.random.SeedSequence([seed,811]))
    rows={}
    for fam in (0,1):
        for lag in (1,3,6):
            p=0.
            for _ in range(n):
                start=rng.normal(0,.1,N);H=rng.uniform(.48,.62);noise=rng.normal(0,.15,(lag+1,2))
                for cue in (0,1):
                    h=b.forward(obs(fam,cue,False,H,noise[0]),start)
                    for k in range(1,lag):
                        h=b.forward(obs(fam,None,False,H,noise[k]),h)
                    h=b.forward(obs(fam,None,True,H,noise[lag]),h)
                    p+=b.probs(h)[cue^(fam*flip)]/(2*n)
            rows[f"{'AB'[fam]}{lag}"]=float(p)
    return rows
def write(path,rows):
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def run(seed,mode,gain,lr,share,flip,choices,root):
    start=time.perf_counter();b=Brain(seed,mode,gain,lr)
    rng=np.random.default_rng(np.random.SeedSequence([seed,701]))
    cues=rng.integers(0,2,choices);lags=rng.choice([1,3,6],choices)
    uf=rng.random(choices);noise=rng.normal(0,.15,(choices,7,2))
    split=choices//2;H=BASE;rows=[];probes=[];pre=None
    def take(i,p):
        return dict(choice=i,phase=int(i>=split),**p)
    probes.append(take(0,probe(b,seed,0)))
    for i in range(choices):
        if i==split:
            pre=snapshot(b)
            probes.append(take(i,probe(b,seed,0)))
            probes.append(take(i,probe(b,seed,int(flip))))
        fam=int(uf[i]>=(.5 if i<split else share))
        cue=int(cues[i]);lag=int(lags[i]);correct=cue^(fam*int(flip and i>=split))
        b.traces.clear()
        for k in range(lag+1):
            H+=.4*(BASE-H)
            b.advance(obs(fam,cue if k==0 else None,k==lag,H,noise[i,k]))
        a,d,p=b.choose();H=float(np.clip(H+(.12 if a==correct else -.12),0,1))
        r=-(H-TARGET)**2;b.learn(d,r)
        rows.append(dict(choice=i+1,family=fam,lag=lag,cue=cue,action=a,correct=int(a==correct),H=H,reward=r))
        if (i+1)%200==0 and i+1!=split:
            probes.append(take(i+1,probe(b,seed,int(flip and i+1>split))))
    if probes[-1]["choice"]!=choices:probes.append(take(choices,probe(b,seed,int(flip))))
    post=snapshot(b)
    # Core/readout cross-swaps are interventions, not a unique attribution:
    # representations can co-adapt and be incompatible across times.
    swaps={}
    for name,core,head in (("pre_pre",pre,pre),("pre_post",pre,post),("post_pre",post,pre),("post_post",post,post)):
        restore(b,{**{k:core[k] for k in ("X","R","b")},**{k:head[k] for k in ("A","a")}})
        swaps[name]=probe(b,seed,int(flip),n=192)
    restore(b,post)
    before=probe(b,seed,int(flip),n=192)
    # Decode linear accessibility of original cue from hidden state, with a
    # separately generated balanced train/test set. This is not agent training.
    def dec(p):
        restore(b,p);out={}
        for fam in (0,1):
            for lag in (1,3,6):
                rg=np.random.default_rng(np.random.SeedSequence([seed,999,fam,lag]))
                hs=[];ys=[]
                for i in range(400):
                    h=rg.normal(0,.1,N);H=rg.uniform(.48,.62);q=i%2
                    for k in range(lag+1):
                        h=b.forward(obs(fam,q if k==0 else None,k==lag,H,rg.normal(0,.15,2)),h)
                    hs.append(np.r_[h,1.]);ys.append(2*q-1)
                X=np.array(hs);y=np.array(ys)
                w=np.linalg.solve(X[:200].T@X[:200]+.001*np.eye(N+1),X[:200].T@y[:200])
                out[f"{'AB'[fam]}{lag}"]=float(np.mean((X[200:]@w>0)==(y[200:]>0)))
        return out
    decoder={"pre":dec(pre),"post":dec(post)}
    restore(b,post)
    base=probe(b,seed,int(flip),n=192)
    p0=swaps["pre_pre"]
    phase1=probe(b,seed,int(flip),n=16) # overwritten below from pre
    restore(b,pre);phase1=probe(b,seed,0,n=192);restore(b,post)
    postrows=[p for p in probes if p["choice"]>=split and p["phase"]==1]
    # exclude pre-switch row which is logged with old mapping
    postrows=postrows[1:]
    revision=next((p["choice"]-split for p in postrows if min(p[f"B{l}"] for l in (1,3,6))>=.9),None)
    out=root/f"{mode}_g{gain}_A{share}_flip{int(flip)}_s{seed}"
    out.mkdir(parents=True,exist_ok=False)
    write(out/"choices.csv",rows);write(out/"probes.csv",probes)
    np.savez_compressed(out/"pre.npz",**pre);np.savez_compressed(out/"post.npz",**post)
    res=dict(seed=seed,mode=mode,gain=gain,lr=lr,share=share,flip=flip,choices=choices,phase1=phase1,phase2=base,revision_steps=revision,swaps=swaps,decoder=decoder,seconds=time.perf_counter()-start)
    (out/"summary.json").write_text(json.dumps(res,indent=2))
    print(json.dumps({k:res[k] for k in ("seed","mode","gain","share","flip","phase1","phase2","revision_steps","seconds")}),flush=True)
def main():
    a=argparse.ArgumentParser()
    a.add_argument("--seed",type=int,default=0);a.add_argument("--seeds",type=int,default=1)
    a.add_argument("--modes",default="fixed,learned");a.add_argument("--gains",default=".9,.5")
    a.add_argument("--shares",default=".5,.05");a.add_argument("--choices",type=int,default=6000)
    a.add_argument("--lr",type=float,default=.03);a.add_argument("--no-flip",action="store_true")
    a.add_argument("--out",default="continual_results");c=a.parse_args()
    assert c.choices>=400 and c.choices%400==0
    root=Path(c.out);root.mkdir(exist_ok=True)
    for seed in range(c.seed,c.seed+c.seeds):
        for mode in c.modes.split(","):
            for gain in map(float,c.gains.split(",")):
                for share in map(float,c.shares.split(",")):
                    run(seed,mode,gain,c.lr,share,not c.no_flip,c.choices,root)
if __name__=="__main__":main()
