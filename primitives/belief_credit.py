"""Fixed-topology online exact RTRL, slow weights, null modulation and residual context pool.
RTRL is exact with frozen weights, approximate across optimizer updates.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1';os.environ['MKL_NUM_THREADS']='1'
import numpy as np, json,time,argparse
from pathlib import Path
from numba import njit
from online_credit import init,rng
from context_credit import stream
MODES=('base','cold','anneal','thin','null','belief_fast','belief_slow')
# Model kind 0=base, 1=null rank1, 2=belief. All but thin have 224 learned scalars.
def config(seed,mode):
    kind=2 if mode.startswith('belief') else 1 if mode=='null' else 0
    n=28 if kind==2 else 32;degree=3 if kind==2 else 2 if mode in ('thin','null') else 4
    w,C=init(seed);r=rng(seed,901);mask=np.zeros((n,n),bool)
    for i in range(n):
        j=(i-1)%n;pool=np.setdiff1d(np.arange(n),[i,j]);mask[i,[i,j,*r.choice(pool,2,replace=False)[:degree-2]]]=True
    if kind==2:
        C=C[:,:n];q,_=np.linalg.qr(C.T);C=q.T
    W=w[0][:n,:n]*mask;W*=.95/max(abs(np.linalg.eigvals(W)));i,j=np.where(mask);p=np.r_[W[i,j],w[1][:,:n].ravel()]
    r=rng(seed,915)
    if kind==1:p=np.r_[p,r.normal(0,.15,32),r.normal(0,.15,32)]
    if kind==2:
        # W84 U84 residual projection R8 action input A12 bias4 modulation M28 readout v4.
        p=np.r_[p,r.normal(0,.25,8),r.normal(0,.10,12),np.zeros(4),r.normal(0,.20,28),r.normal(0,.5,4)]
    assert len(p)==(160 if mode=='thin' else 224)
    return p.astype('f'),C.astype('f'),j.reshape(n,degree).astype(np.int64),kind,.984 if mode=='belief_slow' else .5

@njit(cache=True)
def advance_state(par,C,cols,kind,rho,z,a,o,visible,S,do_grad):
    n=C.shape[1];deg=cols.shape[1];E=n*deg;off=E+3*n;P=len(par);N=len(z)
    W=par[:E].reshape(n,deg);U=par[E:off].reshape(3,n);f=np.tanh(z[:n]);df=1-f*f;g=f*(1+U[a]);Jg=np.zeros((n,N),np.float32);B=np.zeros((N,P),np.float32)
    for i in range(n):Jg[i,i]=df[i]*(1+U[a,i])
    if kind==1:
        Q=np.eye(n,dtype=np.float32)-C.T@C;q=np.tanh(Q@z[:n]);v=par[off:off+n];u=par[off+n:off+2*n];k=np.dot(u,q);g=f*(1+U[a]+v*k);dk=(u*(1-q*q))@Q
        for i in range(n):
            for j in range(n):Jg[i,j]=f[i]*v[i]*dk[j]
            Jg[i,i]+=df[i]*(1+U[a,i]+v[i]*k)
    elif kind==2:
        M=par[off+24:off+24+n];v=par[off+24+n:];b=z[n:];k=np.dot(v,b);g=f*(1+U[a]+M*k)
        for i in range(n):
            Jg[i,i]=df[i]*(1+U[a,i]+M[i]*k)
            for j in range(4):Jg[i,n+j]=f[i]*M[i]*v[j]
    p=np.zeros(n,np.float32);J=np.zeros((n,N),np.float32)
    for i in range(n):
        for k0 in range(deg):
            j=cols[i,k0];wij=W[i,k0];p[i]+=wij*g[j];B[i,i*deg+k0]=g[j];B[i,E+a*n+j]+=wij*f[j]
            for l in range(N):J[i,l]+=wij*Jg[j,l]
            if kind==1:
                B[i,off+j]+=wij*f[j]*k
                for l in range(n):B[i,off+n+l]+=wij*f[j]*v[j]*q[l]
            elif kind==2:
                B[i,off+24+j]+=wij*f[j]*k
                for l in range(4):B[i,off+24+n+l]+=wij*f[j]*M[j]*b[l]
    D=J@S+B[:n] if do_grad else B[:n];y=C@p;e=y-o if visible else np.zeros(2,np.float32);grad=(C.T@e)@D
    zz=np.empty(N,np.float32);zz[:n]=p-C.T@e if visible else p
    SS=np.zeros_like(S)
    if do_grad:SS[:n]=D-C.T@(C@D) if visible else D
    if kind==2:
        R=par[off:off+8].reshape(4,2);A=par[off+8:off+20].reshape(3,4);bias=par[off+20:off+24];b=z[n:]
        # Feedback is the observed residual; use no invented residual during rollout.
        h=np.tanh(R@e+A[a]+bias);zz[n:]=rho*b+(1-rho)*h
        if do_grad:
            de=C@D if visible else np.zeros((2,P),np.float32);Dh=R@de
            for i in range(4):
                Dh[i,off+2*i:off+2*i+2]+=e;Dh[i,off+8+a*4+i]+=1;Dh[i,off+20+i]+=1
                SS[n+i]=rho*S[n+i]+(1-rho)*(1-h[i]*h[i])*Dh[i]
    return zz,y,grad,SS

@njit(cache=True)
def train(par,C,cols,kind,rho,actions,obs,vis,mode,checkpoints):
    z=np.zeros(32,np.float32);n=C.shape[1];z[:n]=C.T@obs[0];S=np.zeros((32,len(par)),np.float32);mm=np.zeros_like(par);vv=mm.copy();b1=np.float32(1);b2=np.float32(1);num=0;save=np.zeros((len(checkpoints),len(par)),np.float32);save[0]=par;ix=1
    for t in range(len(actions)):
        z,y,g,S=advance_state(par,C,cols,kind,rho,z,actions[t],obs[t+1],vis[t+1],S,True)
        if not np.isfinite(S).all() or not np.isfinite(z).all() or not np.isfinite(g).all():return save,t+1,num
        if vis[t+1]:
            num+=1;g/=max(1.,np.sqrt(np.sum(g.astype(np.float64)**2)));mm=np.float32(.9)*mm+np.float32(.1)*g;vv=np.float32(.999)*vv+np.float32(.001)*g*g;b1*=np.float32(.9);b2*=np.float32(.999)
            lr=.00015 if mode==1 or (mode==2 and t>=len(actions)//2) else .001
            par-=lr*(mm/(1-b1))/(np.sqrt(vv/(1-b2))+1e-8)
        if ix<len(checkpoints) and t+1==checkpoints[ix]:save[ix]=par;ix+=1
    return save,len(actions),num

def predict_batch(p,C,cols,kind,rho,z,a,o=None,m=None):
    n=C.shape[1];deg=cols.shape[1];E=n*deg;off=E+3*n;W=p[:E].reshape(n,deg);U=p[E:off].reshape(3,n);f=np.tanh(z[:,:n]);g=f*(1+U[a]);
    if kind==1:
        q=np.tanh(z[:,:n]-(z[:,:n]@C.T)@C);k=q@p[off+n:off+2*n];g+=f*p[off:off+n]*k[:,None]
    elif kind==2:
        k=z[:,n:]@p[off+24+n:];g+=f*p[off+24:off+24+n]*k[:,None]
    prior=np.sum(g[:,cols]*W[None,:,:],axis=2);y=prior@C.T
    e=np.zeros_like(y) if o is None else (y-o)*m[:,None];zz=prior-e@C
    if kind==2:
        R=p[off:off+8].reshape(4,2);A=p[off+8:off+20].reshape(3,4);bias=p[off+20:off+24];b=rho*z[:,n:]+(1-rho)*np.tanh(e@R.T+A[a]+bias);zz=np.column_stack((zz,b))
    return zz,y

def selftest():
    r=rng(0,81)
    for mode in ('base','null','belief_fast','belief_slow'):
        p,C,cols,kind,rho=config(0,mode);z=r.normal(0,.2,32).astype('f');o=r.normal(0,.3,2).astype('f');S=r.normal(0,.05,(32,len(p))).astype('f');a=1
        for visible in (False,True):
            zz,y,g,D=advance_state(p,C,cols,kind,rho,z,a,o,visible,S,True);bb,yy=predict_batch(p,C,cols,kind,rho,z[None],np.array([a]),o[None],np.array([visible]));assert np.allclose(zz,bb[0],atol=1e-6)
            for k in [0,3,30,len(p)//2,len(p)-1]:
                pp=p.copy();pm=p.copy();eps=.001;pp[k]+=eps;pm[k]-=eps
                zp,yp=predict_batch(pp,C,cols,kind,rho,(z+eps*S[:,k])[None],np.array([a]),o[None],np.array([visible]));zm,ym=predict_batch(pm,C,cols,kind,rho,(z-eps*S[:,k])[None],np.array([a]),o[None],np.array([visible]));assert np.allclose((zp-zm)[0]/(2*eps),D[:,k],atol=3e-4),(mode,k,visible,np.max(abs((zp-zm)[0]/(2*eps)-D[:,k])))
    print('PASS all four model derivatives including residual-feedback path, visible/missing')

def run(seed,world,mode,steps,out):
    p,C,cols,kind,rho=config(seed,mode);a,o,m,rules,y=stream(seed,world,steps,64);ticks=np.unique(np.r_[0,12000,24000,48000,72000,steps]);ticks=ticks[ticks<=steps].astype(np.int64);start=time.perf_counter();save,done,obs=train(p,C,cols,kind,rho,a,o,m,1 if mode=='cold' else 2 if mode=='anneal' else 0,ticks);out.mkdir(exist_ok=True,parents=True);key=f'{world}_{mode}_s{seed}'
    q=dict(world=world,mode=mode,seed=seed,steps=steps,completed=int(done),observed=int(obs),params=len(p),seconds=time.perf_counter()-start,success=bool(done==steps and np.isfinite(save[-1]).all() and np.any(save[-1])))
    np.savez_compressed(out/(key+'.npz'),par=save,C=C,cols=cols,kind=kind,rho=rho,ticks=ticks);(out/(key+'.json')).write_text(json.dumps(q,indent=2));print(key,q,flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--selftest',action='store_true');ap.add_argument('--seed',type=int,default=3);ap.add_argument('--world',default='polarity');ap.add_argument('--mode',choices=MODES,default='base');ap.add_argument('--steps',type=int,default=96000);ap.add_argument('--out',default='validation');x=ap.parse_args();selftest() if x.selftest else run(x.seed,x.world,x.mode,x.steps,Path(x.out))
