"""Track B pilot: supervised rhythmic continuation, no phase or stop flag.
Matched leaky tanh model, reservoir / BPTT / diagonal forward eligibility.
Not a reproduction of spiking e-prop. Training trials share frozen weights;
one Adam update per batch. All models receive identical target trajectory.
"""
import argparse,json,time
from pathlib import Path
import numpy as np
N=32; LEAK=.5; B=8
def init(seed,rho):
    r=np.random.default_rng(np.random.SeedSequence([seed,101]))
    q,_=np.linalg.qr(r.normal(size=(N,N)))
    return [r.normal(0,.3,(N,1)),q*rho,np.zeros(N),r.normal(0,.1,N),np.zeros(1)]
def data(period,phase,cycles=4):
    t=np.arange(period*(4+cycles))
    y=np.sin(2*np.pi*t[:,None]/period+phase[None,:])
    x=y.copy();x[4*period:]=0
    return x,y
def forward(w,x,reset=None):
    X,R,b,A,a=w;T,B=x.shape
    h=np.zeros((T+1,B,N));raw=np.zeros((T,B,N))
    for t in range(T):
        if t==reset:h[t]=0
        raw[t]=np.tanh(x[t,:,None]*X[:,0]+h[t]@R.T+b)
        h[t+1]=(1-LEAK)*h[t]+LEAK*raw[t]
    return h,raw,h[1:]@A+a[0]
def gradient(w,x,y,mode):
    X,R,b,A,a=w;T,B=x.shape
    h,raw,p=forward(w,x)
    d=2*(p-y)/(T*B)
    g=[np.zeros_like(v) for v in w]
    g[3]=np.einsum("tb,tbn->n",d,h[1:]);g[4][0]=d.sum()
    if mode=="reservoir":return g
    if mode=="bptt":
        dh=np.zeros((B,N))
        for t in reversed(range(T)):
            dh+=d[t,:,None]*A
            dz=dh*LEAK*(1-raw[t]**2)
            g[0][:,0]+=dz.T@x[t];g[1]+=dz.T@h[t];g[2]+=dz.sum(0)
            dh=(1-LEAK)*dh+dz@R
    else:
        # Local diagonal temporal Jacobian: ignores cross-unit credit paths.
        eX=np.zeros((B,N));eR=np.zeros((B,N,N));eb=np.zeros((B,N))
        for t in range(T):
            local=LEAK*(1-raw[t]**2)
            j=(1-LEAK)+local*np.diag(R)
            eX=j*eX+local*x[t,:,None]
            eR=j[:,:,None]*eR+local[:,:,None]*h[t,:,None,:]
            eb=j*eb+local
            s=d[t,:,None]*A
            g[0][:,0]+=(s*eX).sum(0)
            g[1]+=np.einsum("bi,bij->ij",s,eR)
            g[2]+=(s*eb).sum(0)
    return g
def evaluate(w,seed):
    rng=np.random.default_rng(np.random.SeedSequence([seed,303]))
    phase=rng.uniform(-np.pi,np.pi,64)
    result={}
    for period in (5,10,6,8,15,20):
        x,y=data(period,phase,cycles=12)
        h,_,p=forward(w,x);_,_,z=forward(w,x,reset=4*period)
        def mse(a,b):return float(np.mean((a-b)**2))
        s=4*period
        result[str(period)]=dict(observed_mse=mse(p[:s],y[:s]),silent_mse=mse(p[s:s+4*period],y[s:s+4*period]),last_mse=mse(p[-period:],y[-period:]),reset_mse=mse(z[s:s+4*period],y[s:s+4*period]),first_cycle_mse=mse(p[s:s+period],y[s:s+period]),late_rms=float(np.sqrt(np.mean(p[-period:]**2))),state_delta=float(np.mean(np.linalg.norm(h[-period+1:]-h[-period:-1],axis=-1))))
    return result
def run(seed,rho,mode,batches,out):
    w=init(seed,rho);initial=[v.copy() for v in w]
    m=[np.zeros_like(v) for v in w];v=[np.zeros_like(a) for a in w]
    rng=np.random.default_rng(np.random.SeedSequence([seed,202]))
    periods=np.tile([5,10],(batches+1)//2)[:batches];rng.shuffle(periods)
    ticks=0;start=time.perf_counter()
    for k,period in enumerate(periods,1):
        x,y=data(int(period),rng.uniform(-np.pi,np.pi,B))
        g=gradient(w,x,y,mode)
        norm=max(1.,np.sqrt(sum(np.sum(a*a) for a in g)))
        for j in range(len(w)):
            a=g[j]/norm;m[j]=.9*m[j]+.1*a;v[j]=.999*v[j]+.001*a*a
            w[j]-=.003*(m[j]/(1-.9**k))/(np.sqrt(v[j]/(1-.999**k))+1e-8)
        ticks+=x.size
    post=evaluate(w,seed);pre=evaluate(initial,seed)
    res=dict(seed=seed,rho=rho,mode=mode,batches=batches,train_state_updates=ticks,train_trials=batches*B,initial=pre,final=post,core_change=float(np.linalg.norm(w[1]-initial[1])),spectral_radius=float(max(abs(np.linalg.eigvals(w[1])))),seconds=time.perf_counter()-start,eligibility_state_scalars_per_trial=(N*N+2*N if mode=="eligibility" else 0),note="BPTT stores trial states; eligibility carries diagonal traces; both accumulate gradient across batch.")
    out.mkdir(parents=True,exist_ok=True)
    key=f"{mode}_rho{rho}_s{seed}"
    (out/(key+".json")).write_text(json.dumps(res,indent=2))
    np.savez_compressed(out/(key+".npz"),X=w[0],R=w[1],b=w[2],A=w[3],a=w[4])
    print(json.dumps({k:res[k] for k in ("seed","rho","mode","core_change","spectral_radius","seconds")}|{"MSE":{k:round(q["silent_mse"],4) for k,q in post.items()},"late":{k:round(q["late_rms"],4) for k,q in post.items()}}),flush=True)
def selftest():
    w=init(0,.5);r=np.random.default_rng(5);x,y=data(5,r.uniform(-np.pi,np.pi,2))
    g=gradient(w,x,y,"bptt")
    for j,a in enumerate(w):
        for idx in list(np.ndindex(a.shape))[:5]:
            old=a[idx];a[idx]=old+1e-6;u=np.mean((forward(w,x)[2]-y)**2);a[idx]=old-1e-6;d=np.mean((forward(w,x)[2]-y)**2);a[idx]=old
            assert abs((u-d)/2e-6-g[j][idx])<1e-7
    # In uncoupled recurrent dynamics diagonal eligibility is exact.
    w[1]=np.diag(np.diag(w[1]))
    g=gradient(w,x,y,"bptt");q=gradient(w,x,y,"eligibility")
    assert max(np.max(abs(a-b)) for a,b in zip(g,q))<1e-10
    print("PASS BPTT finite differences and uncoupled eligibility equality")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--seed",type=int,default=0);p.add_argument("--rho",type=float,default=.5);p.add_argument("--mode",default="reservoir");p.add_argument("--batches",type=int,default=250);p.add_argument("--selftest",action="store_true");p.add_argument("--out",default="dyn_interval_pilot");a=p.parse_args()
    if a.selftest:selftest()
    else:run(a.seed,a.rho,a.mode,a.batches,Path(a.out))
