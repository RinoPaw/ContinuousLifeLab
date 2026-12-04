"""Magnitude top-k competition. No task labels in the learner."""
import argparse,csv,json,time
from pathlib import Path
import numpy as np
from memory_lab import Brain,N,BASE,TARGET
from continual_lab import obs,snapshot,restore,write
from saturation_diagnose import fit,acc,cosine

def mask(h,k):
    if k==N:return np.ones_like(h,dtype=bool)
    idx=np.argsort(-np.abs(h),axis=-1,kind="stable")[...,:k]
    m=np.zeros_like(h,dtype=bool);np.put_along_axis(m,idx,True,axis=-1)
    return m
class Sparse(Brain):
    def __init__(self,seed,gain,k):
        super().__init__(seed,"learned",gain,.03);self.k=k;self.scale=np.sqrt(N/k)
    def forward(self,x,h):
        z=np.tanh(self.X@x+self.R@h+self.b)
        return z*mask(z,self.k)*self.scale
    def advance(self,x):
        old=self.h.copy();raw=np.tanh(self.X@x+self.R@old+self.b)
        m=mask(raw,self.k);self.h=raw*m*self.scale
        self.traces.append((x,old,self.h.copy(),m))
        return m
    def grads(self,d):
        gX=np.zeros_like(self.X);gR=np.zeros_like(self.R);gb=np.zeros_like(self.b)
        dh=self.A.T@d
        for x,old,h,m in reversed(self.traces):
            dz=dh*m*self.scale*(1-(h/self.scale)**2)
            gX+=np.outer(dz,x);gR+=np.outer(dz,old);gb+=dz;dh=self.R.T@dz
        return gX,gR,gb
    def learn(self,d,r):
        adv=(r-self.base)/.05;self.base=.98*self.base+.02*r
        g=[adv*v for v in self.grads(d)]
        raw=float(np.sqrt(sum(np.sum(v*v) for v in g)));norm=max(1.,raw)
        self.X+=self.lr*g[0]/norm;self.R+=self.lr*g[1]/norm;self.b+=self.lr*g[2]/norm
        self.A+=self.lr*adv*np.outer(d,self.h);self.a+=self.lr*adv*d
        self.traces.clear()
        return raw
def batch(b,r,fam,lag,n):
    starts=[];hs=[];noise=[]
    for i in range(n):
        starts.append(r.normal(0,.1,N));hs.append(r.uniform(.48,.62));noise.append(r.normal(0,.15,(lag+1,2)))
    z=np.repeat(np.array(starts)[:,None,:],2,axis=1);noise=np.array(noise)
    for t in range(lag+1):
        x=np.zeros((n,2,12));x[:,:,2]=t==lag;x[:,:,3]=np.array(hs)[:,None];x[:,:,4:6]=noise[:,t,None,:]
        if t==0:
            x[:,0,(0,1,6,7)[fam*2]]=1.;x[:,1,(0,1,6,7)[fam*2+1]]=1.
        raw=np.tanh(x@b.X.T+z@b.R.T+b.b);m=mask(raw,b.k);z=raw*m*b.scale
        if t==0:first=m.copy()
    return z,first,m
def probe(b,seed,flip,n=192):
    r=np.random.default_rng(np.random.SeedSequence([seed,811]));out={}
    for fam in (0,1):
        for lag in (1,3,6):
            h,_,_=batch(b,r,fam,lag,n);z=h@b.A.T+b.a
            e=np.exp(z-z.max(axis=-1,keepdims=True));p=e/e.sum(axis=-1,keepdims=True)
            out[f"{'AB'[fam]}{lag}"]=float((p[:,0,fam*flip].mean()+p[:,1,1^(fam*flip)].mean())/2)
    return out
def diag(b,pre,post,seed):
    swaps={}
    for name,c,h in (("pre_pre",pre,pre),("pre_post",pre,post),("post_pre",post,pre),("post_post",post,post)):
        restore(b,{**{k:c[k] for k in ("X","R","b")},**{k:h[k] for k in ("A","a")}})
        swaps[name]=probe(b,seed,1)
    geom={};support={}
    for lag in (1,3,6):
        packs={}
        for stage,w in (("pre",pre),("post",post)):
            restore(b,w)
            packs[stage]=[batch(b,np.random.default_rng(np.random.SeedSequence([seed,1701,lag])),fam,lag,512) for fam in (0,1)]
            def jac(a,z):return float(np.mean((a&z).sum(-1)/np.maximum(1,(a|z).sum(-1))))
            support[f"{stage}_{lag}"]={name:jac(packs[stage][0][i],packs[stage][1][i]) for i,name in ((1,"cue"),(2,"decision"))}
        for fam in (0,1):
            hp=packs["pre"][fam][0];hq=packs["post"][fam][0]
            wp=fit(hp[:256]);wq=fit(hq[:256]);a=hp[256:];z=hq[256:]
            da=(a[:,1]-a[:,0]).mean(0);dz=(z[:,1]-z[:,0]).mean(0)
            geom[f"{'AB'[fam]}{lag}"]=dict(decode_pre=acc(a,wp),decode_post=acc(z,wq),decode_old_to_new=acc(z,wp),cos=cosine(da,dz),pre_sep=float(np.linalg.norm(da)),post_sep=float(np.linalg.norm(dz)),pre_projection=float((pre["A"][1]-pre["A"][0])@da),post_projection=float((post["A"][1]-post["A"][0])@dz),old_head_on_new=float((pre["A"][1]-pre["A"][0])@dz))
    restore(b,post)
    return swaps,geom,support
def run(seed,k,gain,share,root):
    b=Sparse(seed,gain,k);r=np.random.default_rng(np.random.SeedSequence([seed,701]))
    choices=6000;split=3000
    cues=r.integers(0,2,choices);lags=r.choice([1,3,6],choices);uf=r.random(choices);noise=r.normal(0,.15,(choices,7,2))
    H=BASE;rows=[];probes=[dict(choice=0,**probe(b,seed,0,96))]
    counts=np.zeros((2,2,N),int);ticks=np.zeros((2,2),int)
    for i in range(choices):
        if i==split:
            pre=snapshot(b);p1=probe(b,seed,0);probes.extend([dict(choice=i,**p1),dict(choice=i,**probe(b,seed,1))])
        phase=int(i>=split);fam=int(uf[i]>=(.5 if not phase else share));cue=int(cues[i]);lag=int(lags[i]);correct=cue^(fam*phase)
        b.traces.clear()
        for t in range(lag+1):
            H+=.4*(BASE-H);m=b.advance(obs(fam,cue if t==0 else None,t==lag,H,noise[i,t]))
            counts[phase,fam]+=m;ticks[phase,fam]+=1
        a,d,p=b.choose();H=float(np.clip(H+(.12 if a==correct else -.12),0,1));reward=-(H-TARGET)**2
        old=b.R.copy();norm=b.learn(d,reward)
        rows.append(dict(choice=i+1,fam=fam,lag=lag,cue=cue,correct=int(a==correct),p_correct=float(p[correct]),reward=reward,raw_core_grad=norm,R_update=float(np.linalg.norm(b.R-old))))
        if (i+1)%200==0 and i+1!=split:probes.append(dict(choice=i+1,**probe(b,seed,phase,96)))
    post=snapshot(b);p2=probe(b,seed,1)
    swaps,geom,support=diag(b,pre,post,seed)
    freq=counts/np.maximum(1,ticks[:,:,None])
    revision=next((p["choice"]-split for p in probes if p["choice"]>split and min(p[f"B{l}"] for l in (1,3,6))>=.9),None)
    out=root/f"k{k}_g{gain}_A{share}_s{seed}";out.mkdir(parents=True,exist_ok=False)
    write(out/"steps.csv",rows);write(out/"probes.csv",probes)
    np.savez_compressed(out/"pre.npz",**pre);np.savez_compressed(out/"post.npz",**post)
    res=dict(seed=seed,k=k,gain=gain,share=share,phase1=p1,phase2=p2,revision=revision,swaps=swaps,geometry=geom,support=support,activation_frequency=freq.tolist(),active_units=(freq>.01).sum(-1).tolist(),clip_fraction=[float(np.mean([x["raw_core_grad"]>1 for x in rows[lo:hi]])) for lo,hi in ((0,split),(split,choices))],R_update_mean=[float(np.mean([x["R_update"] for x in rows[lo:hi]])) for lo,hi in ((0,split),(split,choices))])
    (out/"summary.json").write_text(json.dumps(res,indent=2))
    print(json.dumps({key:res[key] for key in ("seed","k","gain","share","phase1","phase2","revision","active_units","clip_fraction","R_update_mean")}),flush=True)
def selftest():
    r=np.random.default_rng(88)
    for k in (8,12,32):
        b=Sparse(0,.9,k);xs=r.normal(0,.3,(4,12));start=r.normal(0,.2,N)
        b.h=start.copy()
        for x in xs:
            m=b.advance(x);assert m.sum()==k and np.all(b.h[~m]==0)
        p=b.probs();a=1;mu=.95*p+.025;d=-p.copy();d[a]+=1;d*=.95*p[a]/mu[a]
        gr=b.grads(d)
        def score():
            h=start.copy()
            for x in xs:h=b.forward(x,h)
            return np.log(.95*b.probs(h)[a]+.025)
        for W,G in zip((b.X,b.R,b.b),gr):
            for ix in np.ndindex(W.shape):
                if r.random()>.04:continue
                v=W[ix];W[ix]=v+1e-6;up=score();W[ix]=v-1e-6;dn=score();W[ix]=v
                assert abs((up-dn)/2e-6-G[ix])<1e-7
    print("PASS: top-k mask count, inactive zeros, finite-difference score gradients")
def main():
    p=argparse.ArgumentParser();p.add_argument("--seed",type=int,default=0);p.add_argument("--ks",default="32,12,8");p.add_argument("--share",type=float,default=.05);p.add_argument("--gain",type=float,default=.9);p.add_argument("--out",default="sparse_results");p.add_argument("--selftest",action="store_true");a=p.parse_args()
    if a.selftest:selftest();return
    for k in map(int,a.ks.split(",")):run(a.seed,k,a.gain,a.share,Path(a.out))
if __name__=="__main__":main()
