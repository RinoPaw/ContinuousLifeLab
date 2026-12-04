"""Structural pilot: rate-network local Hebbian / norm / bias homeostasis.
Fixed sparse graph vs random or activity-correlated rewiring.
SORN-inspired, not SORN reproduction. Offline latent probes never train core.
"""
import argparse,json,time
from pathlib import Path
import numpy as np
N=64;DEG=4;E=N*DEG
def init(seed):
    r=np.random.default_rng(np.random.SeedSequence([seed,101]))
    pos=r.random((N,2));dist=np.linalg.norm(pos[:,None,:]-pos[None,:,:],axis=-1)
    mask=np.zeros((N,N),bool)
    for i in range(N):mask[i,r.choice(np.delete(np.arange(N),i),DEG,replace=False)]=True
    R=r.normal(size=(N,N))*mask;R*=.8/max(abs(np.linalg.eigvals(R)))
    X=r.normal(0,.22,(N,2));b=np.zeros(N)
    return R,mask,X,b,dist
def stream(seed,tag,n):
    r=np.random.default_rng(np.random.SeedSequence([seed,tag]))
    a=np.array([.55,.985]);v=r.normal(size=2);z=[]
    for _ in range(n):
        v=a*v+np.sqrt(1-a*a)*r.normal(size=2);z.append(v.copy())
    z=np.array(z);obs=z+r.normal(0,.65,z.shape)
    return obs,z
def simulate(R,X,b,obs,lesion=None):
    h=np.zeros(N);result=[]
    for x in obs:
        h=.5*h+.5*np.tanh(R@h+X@x+b)
        if lesion is not None:h[lesion]=0
        result.append(h.copy())
    return np.array(result)
def acf(h):
    z=h-h.mean(0);var=np.mean(z*z,axis=0)+1e-9
    c=np.array([np.mean(z[:-k]*z[k:],0)/var for k in range(1,65)])
    # first 1/e crossing; descriptive, not exponential fit
    idx=np.argmax(c<np.exp(-1),axis=0)+1
    return np.where(np.any(c<np.exp(-1),axis=0),idx,65)
def probe(R,X,b,seed):
    obs,z=stream(seed,303,9000);h=simulate(R,X,b,obs)
    wobs=np.random.default_rng(np.random.SeedSequence([seed,404])).normal(size=(5000,2))
    tau=acf(simulate(R,X,b,wobs)[100:]);mixed_tau=acf(h[100:3500])
    order=np.argsort(tau,kind="stable");fast=order[:16];slow=order[-16:]
    f=np.column_stack((h,np.ones(len(h))))
    # Fit separate offline diagnostic readouts. No labels used during plasticity.
    def fit(f,y):return np.linalg.solve(f[:4000].T@f[:4000]+.1*np.eye(f.shape[1]),f[:4000].T@y[:4000])
    w=fit(f,z);wf=fit(f[:-1],obs[1:])
    base=fit(np.column_stack((obs,np.ones(len(obs)))),z)
    def loss(f,w,y):return np.mean((f[4500:]@w-y[4500:])**2,axis=0)
    intact=loss(f,w,z); lesions={}
    for name,ids in (("fast",fast),("slow",slow),("random",np.random.default_rng(seed+503).choice(N,16,replace=False))):
        hh=simulate(R,X,b,obs,ids);ff=np.column_stack((hh,np.ones(len(hh))))
        lesions[name]=loss(ff,w,z).tolist()
    return dict(latent_mse=intact.tolist(),raw_obs_mse=loss(np.column_stack((obs,np.ones(len(obs)))),base,z).tolist(),prediction_mse=loss(f[:-1],wf,obs[1:]).tolist(),tau_white=tau.tolist(),tau_mixed=mixed_tau.tolist(),tau_white_spread=float(np.quantile(tau,.9)-np.quantile(tau,.1)),tau_mixed_spread=float(np.quantile(mixed_tau,.9)-np.quantile(mixed_tau,.1)),lesion_mse=lesions)
def run(seed,mode,steps,out):
    R,mask,X,b,dist=init(seed);R0=R.copy();m0=mask.copy();norms=np.linalg.norm(R,axis=1)
    pre=probe(R,X,b,seed)
    obs,_=stream(seed,202,steps);r=np.random.default_rng(np.random.SeedSequence([seed,707]))
    h=np.zeros(N);mean=np.zeros(N);lag=np.zeros((N,N));corr=np.zeros((N,N));var=np.ones(N)*.1;rewires=0
    for t,x in enumerate(obs,1):
        old=h.copy();h=.5*h+.5*np.tanh(R@h+X@x+b)
        mean+=.01*(h-mean);b-=.0005*mean
        R+=.001*(np.outer(h,old)-h[:,None]**2*R)*mask
        # Common per-target L2 budget, not forced final spectral radius.
        R*= (norms/(np.linalg.norm(R,axis=1)+1e-12))[:,None]
        if mode!="fixed":
            v=h-mean;u=old-mean
            lag=.99*lag+.01*np.outer(v,u);var=.99*var+.01*v*v
            if t%200==0:
                corr=abs(lag)/np.sqrt((var[:,None]+.01)*(var[None,:]+.01))
                for i in r.choice(N,8,replace=False):
                    oldj=np.flatnonzero(mask[i])[np.argmin(abs(R[i,mask[i]]))]
                    candidates=np.flatnonzero((~mask[i])&(np.arange(N)!=i)&(mask.sum(0)<10))
                    if not len(candidates):continue
                    weight=np.exp(-2*dist[i,candidates])
                    if mode=="correlation":weight*=.01+corr[i,candidates]
                    j=r.choice(candidates,p=weight/weight.sum())
                    R[i,oldj]=0.;mask[i,oldj]=False;mask[i,j]=True
                    R[i,j]=norms[i]*.1*(1 if lag[i,j]>=0 else -1)
                    R[i]*=norms[i]/np.linalg.norm(R[i]);rewires+=1
        assert mask.sum()==E and np.all(mask.sum(1)==DEG)
    post=probe(R,X,b,seed)
    res=dict(seed=seed,mode=mode,steps=steps,n=N,edges=int(mask.sum()),rewires=rewires,edge_retention=float((mask&m0).sum()/E),initial_rho=float(max(abs(np.linalg.eigvals(R0)))),final_rho=float(max(abs(np.linalg.eigvals(R)))),initial_wire=float(dist[m0].mean()),final_wire=float(dist[mask].mean()),max_out_degree=int(mask.sum(0).max()),pre=pre,post=post)
    out.mkdir(parents=True,exist_ok=True);key=f"{mode}_s{seed}"
    (out/(key+".json")).write_text(json.dumps(res,indent=2));np.savez_compressed(out/(key+".npz"),R=R,mask=mask,X=X,b=b,R0=R0,mask0=m0)
    print(key,"mse",post["latent_mse"],"tau",post["tau_white_spread"],post["tau_mixed_spread"],"wire",round(res["final_wire"],3),"rewires",rewires,flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--seed",type=int,default=0);p.add_argument("--mode",default="fixed");p.add_argument("--steps",type=int,default=10000);p.add_argument("--out",default="struct_timescale_pilot");a=p.parse_args();run(a.seed,a.mode,a.steps,Path(a.out))
