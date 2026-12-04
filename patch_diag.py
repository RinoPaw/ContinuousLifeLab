from pathlib import Path
p=Path("saturation_diagnose.py")
s=p.read_text()
start=s.index("def states(")
end=s.index("def fit(",start)
s=s[:start]+'''def batch_states(b,r,fam,lag,n):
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
'''+s[end:]
p.write_text(s)
