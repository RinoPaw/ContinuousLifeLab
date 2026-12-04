"""Continuous streams, no state reset, no hidden labels used in learning.
RTRL exact frozen-weight derivatives, online carry is a slowly-changing-weight approximation.
Fixed-lag smoother uses local transition errors and a constrained state energy.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import numpy as np,json,argparse,time
from pathlib import Path
from collections import deque
from hidden_state import init,histories,rng,predict,correct
N=32;A=3;P=N*N+A*N

def advance(s,h,a,world):
    if world=='polarity':
        ang=np.where(a==2,h*np.pi/2,0.);h=np.where(a==1,-h,h)
    else:
        h=np.clip(.97*h+.065*(a-1),-.42,.42);ang=h
    c=np.cos(ang);d=np.sin(ang)
    return np.stack((c*s[...,0]-d*s[...,1],d*s[...,0]+c*s[...,1]),-1),h

def data(seed,world,steps):
    r=rng(seed,202);a=r.integers(3,size=steps);theta=r.uniform(-np.pi,np.pi);s=np.array([np.cos(theta),np.sin(theta)])
    h=r.choice([-1.,1.]) if world=='polarity' else r.uniform(-.3,.3)
    y=[s.copy()]
    for aa in a:
        s,h=advance(s,h,aa,world);y.append(s.copy())
    y=np.array(y);o=y+r.normal(0,.03,y.shape);mask=np.ones(steps+1,bool);i=5
    while i<=steps:
        i+=int(r.integers(5,10));n=int(r.integers(1,5));mask[i:i+n]=False;i+=n
    return a,np.where(mask[:,None],o,0).astype('f'),mask

def step(w,C,z,a,o,m):
    W,U=w;f=np.tanh(z);g=f*(1+U[a]);p=W@g
    e=(C@p-o) if m else np.zeros(2,dtype='f');zz=p-C.T@e if m else p
    return zz,p,f,g,e

def direct(w,f,g,a,d):
    W,U=w;gU=np.zeros_like(U);gU[a]=(W.T@d)*f
    return np.outer(d,g),gU

def sensitivity(w,z,a,S):
    W,U=w;f=np.tanh(z);g=f*(1+U[a]);J=W*((1+U[a])*(1-f*f))[None,:];D=J@S
    D[:,:N*N].reshape(N,N,N)[np.arange(N),np.arange(N),:]+=g
    D[:,N*N+a*N:N*N+(a+1)*N]+=W*f[None,:]
    return D

def block_grad(w,C,tape):
    W,U=w;dh=np.zeros(N,dtype='f');G=[np.zeros_like(W),np.zeros_like(U)]
    for z,a,o,m in reversed(tape):
        _,p,f,g,e=step(w,C,z,a,o,m);d=C.T@e+dh
        if m:d-=C.T@(C@dh)
        gg=direct(w,f,g,a,d)
        for j in range(2):G[j]+=gg[j]
        dh=(W.T@d)*(1+U[a])*(1-f*f)
    return G

def smooth_grad(w,C,buffer,K=5):
    W,U=w;z0=buffer[0][0];acts=np.array([q[1] for q in buffer]);obs=np.array([q[2] for q in buffer]);m=np.array([q[3] for q in buffer]);z=np.array([q[4] for q in buffer])
    for _ in range(K):
        prev=np.vstack((z0,z[:-1]));f=np.tanh(prev);g=f*(1+U[acts]);err=z-g@W.T
        dz=err.copy();dz[:-1]-=(err[1:]@W)*(1+U[acts[1:]])*(1-f[1:]**2)
        z-=.15*dz;z[m]+=(obs[m]-z[m]@C.T)@C
    prev=np.vstack((z0,z[:-1]));f=np.tanh(prev);g=f*(1+U[acts]);err=g@W.T-z
    gU=np.zeros_like(U);np.add.at(gU,acts,(err@W)*f)
    return [err.T@g,gU],z

def probe(w,C,world,seed):
    r=rng(seed,303);n=512
    if world=='polarity':
        out={}
        for gap in (0,4,12):
            s,h,z=histories(w,C,'local',seed,gap,n//2);p=predict(w,z,np.full(n,2))@C.T;y,_=advance(s,h,np.full(n,2),world);v=(p*np.stack((-s[:,1],s[:,0]),-1)).sum(1)
            out[f'mse_g{gap}']=float(np.mean((p-y)**2));out[f'acc_g{gap}']=float(np.mean(np.where(v>=0,1,-1)==h))
        s,h,z=histories(w,C,'local',seed,4,n//2)
    else:
        theta=r.uniform(-np.pi,np.pi,n);s=np.stack((np.cos(theta),np.sin(theta)),-1);h=r.uniform(-.35,.35,n);z=s@C
        for t in range(16):
            a=r.integers(3,size=n);s,h=advance(s,h,a,world);p=predict(w,z,a);z=correct(p,s,np.full(n,t%4!=2),C,'local')
        a=np.ones(n,int);y,_=advance(s,h,a,world);p=predict(w,z,a)@C.T
        f=np.column_stack((z,z*s[:,0,None],z*s[:,1,None],np.ones(n)));k=n//2
        coef=np.linalg.solve(f[:k].T@f[:k]+.01*np.eye(f.shape[1]),f[:k].T@h[:k]);err=np.mean((f[k:]@coef-h[k:])**2)
        out={'velocity_r2':float(1-err/np.var(h[k:])), 'one_step_mse':float(np.mean((p-y)**2))}
    p=z.copy();y=s.copy();hh=h.copy();base=s.copy();bv=np.zeros(n)
    for t in range(1,9):
        a=r.integers(3,size=n);p=predict(w,p,a);y,hh=advance(y,hh,a,world)
        if world=='momentum':base,bv=advance(base,bv,a,world)
        if t in (1,2,4,8):
            out[f'roll{t}']=float(np.mean((p@C.T-y)**2))
            if world=='momentum':out[f'zero_velocity{t}']=float(np.mean((base-y)**2))
    return out

def run(seed,world,mode,steps,out):
    w,C=init(seed);w=[v.astype('f') for v in w];C=C.astype('f');a,o,m=data(seed,world,steps);z=o[0]@C
    S=np.zeros((N,P),dtype='f');buf=deque(maxlen=4);tape=[];mm=[np.zeros_like(v) for v in w];vv=[v.copy() for v in mm];num=0;start=time.perf_counter();checks={'0':probe(w,C,world,seed)}
    def update(g,lr):
        nonlocal num
        num+=1;norm=max(1.,np.sqrt(sum(np.sum(v*v) for v in g)))
        for j in range(2):
            v=g[j]/norm;mm[j]=.9*mm[j]+.1*v;vv[j]=.999*vv[j]+.001*v*v
            w[j]-=lr*mm[j]/(1-.9**num)/(np.sqrt(vv[j]/(1-.999**num))+1e-8)
    for t in range(steps):
        aa=a[t];oo=o[t+1];visible=m[t+1];old=z.copy();z,p,f,g,e=step(w,C,z,aa,oo,visible)
        if mode=='rtrl':
            D=sensitivity(w,old,aa,S);gr=(C.T@e)@D;S=D-C.T@(C@D) if visible else D
            if visible:update([gr[:N*N].reshape(N,N),gr[N*N:].reshape(A,N)],.001)
        elif mode=='local':
            if visible:update(direct(w,f,g,aa,C.T@e),.001)
        elif mode=='bptt8':
            tape.append((old,aa,oo,visible))
            if len(tape)==8:
                n=sum(q[3] for q in tape)
                if n:update([v/n for v in block_grad(w,C,tape)],.003)
                tape.clear()
        else:
            buf.append((old,aa,oo,visible,z.copy()))
            if visible:
                grad,zz=smooth_grad(w,C,list(buf));update([v/len(buf) for v in grad],.001)
                oldbuf=list(buf);buf.clear()
                for i,q in enumerate(oldbuf):buf.append((q[0] if i==0 else zz[i-1],q[1],q[2],q[3],zz[i]))
                z=zz[-1].copy()
        if not all(np.isfinite(v).all() for v in w) or not np.isfinite(z).all():raise ValueError('nonfinite '+str(t))
        if t+1 in (2000,6000,12000,24000,steps):checks[str(t+1)]=probe(w,C,world,seed)
    q=dict(seed=seed,world=world,mode=mode,steps=steps,observed=int(m[1:].sum()),updates=num,seconds=time.perf_counter()-start,checkpoints=checks)
    out.mkdir(parents=True,exist_ok=True);key=f'{world}_{mode}_s{seed}';(out/(key+'.json')).write_text(json.dumps(q,indent=2));np.savez_compressed(out/(key+'.npz'),W=w[0],U=w[1],C=C)
    print(key,{k:round(v,4) for k,v in checks[str(steps)].items()},'sec',round(q['seconds'],2),flush=True)

def selftest():
    w,C=init(0);a,o,m=data(0,'polarity',8);z=o[0]@C;S=np.zeros((N,P));tape=[];gr=np.zeros(P)
    for t in range(8):
        old=z.copy();z,p,f,g,e=step(w,C,z,a[t],o[t+1],m[t+1]);D=sensitivity(w,old,a[t],S);gr+=(C.T@e)@D;S=D-C.T@(C@D) if m[t+1] else D;tape.append((old,a[t],o[t+1],m[t+1]))
    g=block_grad(w,C,tape);assert np.allclose(gr,np.concatenate([v.ravel() for v in g]),atol=1e-7)
    print('PASS fixed-weight forward/backward gradient equivalence')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--selftest',action='store_true');p.add_argument('--seed',type=int,default=0);p.add_argument('--world',choices=['polarity','momentum'],default='polarity');p.add_argument('--mode',choices=['local','rtrl','bptt8','smooth'],default='rtrl');p.add_argument('--steps',type=int,default=12000);p.add_argument('--out',default='pilot');a=p.parse_args();selftest() if a.selftest else run(a.seed,a.world,a.mode,a.steps,Path(a.out))
