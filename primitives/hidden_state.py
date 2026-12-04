"""Hidden-polarity controlled dynamics: identical observation, opposite next move.
Same gated recurrent transition, decoder and Adam; local vs temporal gradients.
No latent labels in training. Matched-history probes and privileged reward diagnostic.
"""
import argparse,itertools,json,time
from pathlib import Path
import numpy as np
N=32; A=3; B=16; T=32

def rng(seed,tag): return np.random.default_rng(np.random.SeedSequence([seed,tag]))
def rot(s,m): return np.stack((-s[...,1]*m,s[...,0]*m),axis=-1)
def transition(s,m,a):
    s=np.where((a==2)[...,None],rot(s,m),s)
    return s,np.where(a==1,-m,m)
def init(seed):
    r=rng(seed,101);q,_=np.linalg.qr(r.normal(size=(N,N)));c,_=np.linalg.qr(r.normal(size=(N,2)))
    return [.95*q,r.normal(0,.02,(A,N))],c.T.copy()
def stream(r,masked):
    t=r.uniform(-np.pi,np.pi,B);s=np.stack((np.cos(t),np.sin(t)),axis=-1);m=r.choice([-1.,1.],B)
    y=[s.copy()];a=r.integers(A,size=(T,B))
    for aa in a: s,m=transition(s,m,aa);y.append(s.copy())
    y=np.array(y);o=y+r.normal(0,.03,y.shape);mask=np.ones((T+1,B),bool)
    if masked:
        for j in range(B):
            k=int(r.integers(4,9))
            while k<=T:
                n=int(r.integers(1,5));mask[k:k+n,j]=False;k+=n+int(r.integers(5,10))
    return a,np.where(mask[...,None],o,0.),mask
def predict(w,z,a):
    W,U=w;return (np.tanh(z)*(1+U[a]))@W.T
def correct(z,o,m,C,mode):
    if mode=='lift':v=o@C
    else:v=z+(o-z@C.T)@C
    return np.where(m[...,None],v,z)
def gradients(w,C,a,o,mask,mode,credit=8):
    W,U=w;z=o[0]@C;gW=np.zeros_like(W);gU=np.zeros_like(U);tape=[];loss=0.
    denom=mask[1:].sum()*2
    for t in range(len(a)):
        aa=a[t];f=np.tanh(z);g=f*(1+U[aa]);prior=g@W.T
        err=(prior@C.T-o[t+1])*mask[t+1,:,None];e=err@C/denom
        loss+=.5*np.sum(err**2)/denom;tape.append((aa,f,g,e,mask[t+1]))
        z=correct(prior,o[t+1],mask[t+1],C,mode)
    dh=np.zeros_like(z)
    for t in reversed(range(len(a))):
        aa,f,g,e,m=tape[t]
        if mode=='temporal':
            if (t+1)%credit==0:dh.fill(0.)
            d=e+dh-m[:,None]*(dh@C.T)@C
        else:d=e
        gW+=d.T@g;dg=d@W;np.add.at(gU,aa,dg*f)
        dh=dg*(1+U[aa])*(1-f*f)
    return loss,[gW,gU]
def histories(w,C,mode,seed,gap=4,n=512):
    r=rng(seed,303);theta=r.uniform(-np.pi,np.pi,n);s0=np.stack((np.cos(theta),np.sin(theta)),axis=-1)
    s=np.repeat(s0,2,axis=0);m=np.tile([-1.,1.],n)
    prev=rot(s,-m);z=prev@C
    a=np.full(len(s),2);z=correct(predict(w,z,a),s,np.ones(len(s),bool),C,mode)
    for k in range(gap):
        aa=np.repeat(r.integers(0,2,n),2);s,m=transition(s,m,aa)
        visible=np.full(len(s),k%2==1 or k==gap-1)
        z=correct(predict(w,z,aa),s,visible,C,mode)
    return s,m,z
def assess(w,C,mode,seed):
    out={}
    for gap in (0,4,12):
        s,m,z=histories(w,C,mode,seed,gap)
        pp=predict(w,z,np.full(len(s),2))@C.T;truth=rot(s,m)
        tang=rot(s,np.ones(len(s)));v=(pp*tang).sum(1)
        out[f'move_mse_g{gap}']=float(np.mean((pp-truth)**2))
        out[f'direction_g{gap}']=float(np.mean(np.where(v>=0,1,-1)==m))
        out[f'pair_sep_g{gap}']=float(np.mean(np.linalg.norm(pp[::2]-pp[1::2],axis=1)))
        # A rotation-equivariant representation of polarity may require a bilinear probe.
        n=len(z)//2
        for name,f in [('linear',z),('bilinear',np.column_stack((z,z*s[:,0,None],z*s[:,1,None])))]:
            f=np.column_stack((f,np.ones(len(z))))
            coef=np.linalg.solve(f[:n].T@f[:n]+.01*np.eye(f.shape[1]),f[:n].T@m[:n])
            out[f'{name}_decode_g{gap}']=float(np.mean(np.where(f[n:]@coef>=0,1,-1)==m[n:]))
    s,m,z=histories(w,C,mode,seed,4);r=rng(seed,404)
    y=s.copy();p=z.copy();mm=m.copy()
    for t in range(1,9):
        a=np.repeat(r.integers(A,size=len(s)//2),2);y,mm=transition(y,mm,a);p=predict(w,p,a)
        if t in (1,2,4,8):out[f'roll{t}']=float(np.mean((p@C.T-y)**2))
    # Strict two-step reward for negative polarity; no reward used during learning.
    keep=m==-1;s=s[keep];m=m[keep];z=z[keep]
    def reward(x,y,a):
        cross=x[:,0]*y[:,1]-x[:,1]*y[:,0]
        return np.zeros(len(x)) if a==0 else np.full(len(x),-.03) if a==1 else cross-.03
    seq=list(itertools.product(range(A),repeat=2));true=[];pred=[];first=[]
    for a,b in seq:
        y1,m1=transition(s,m,np.full(len(s),a));y2,m2=transition(y1,m1,np.full(len(s),b))
        p1=predict(w,z,np.full(len(s),a));p2=predict(w,p1,np.full(len(s),b))
        r1=reward(s,p1@C.T,a);r2=reward(p1@C.T,p2@C.T,b)
        first.append(r1);pred.append(r1+.95*r2);true.append(reward(s,y1,a)+.95*reward(y1,y2,b))
    pred=np.array(pred);true=np.array(true);first=np.array(first);idx=np.arange(len(s))
    choice=pred.argmax(0);greedy=first[::A].argmax(0)
    # Same computed tree: greedy selects first using immediate predicted reward only.
    greedy2=np.array([pred[g*A:(g+1)*A,i].argmax()+g*A for i,g in enumerate(greedy)])
    best=true.max(0)
    for name,c in [('H2',choice),('H1',greedy2),('shift',(choice+3)%9)]:
        out[name+'_regret']=float(np.mean(best-true[c,idx]));out[name+'_success']=float(np.mean(c==5))
    out['oracle_regret']=0.;out['oracle_H1_regret']=float(np.mean(best));out['random_regret']=float(np.mean(best-true.mean(0)))
    return out
def run(seed,mode,masked,batches,out):
    w,C=init(seed);mm=[np.zeros_like(v) for v in w];vv=[v.copy() for v in mm]
    r=rng(seed,202);check={'0':assess(w,C,mode,seed)};start=time.perf_counter();obs=0
    for t in range(1,batches+1):
        a,o,m=stream(r,masked);obs+=m[1:].sum();loss,g=gradients(w,C,a,o,m,mode)
        norm=max(1.,np.sqrt(sum((v*v).sum() for v in g)))
        for j in range(2):
            g[j]/=norm;mm[j]=.9*mm[j]+.1*g[j];vv[j]=.999*vv[j]+.001*g[j]**2
            w[j]-=.003*(mm[j]/(1-.9**t))/(np.sqrt(vv[j]/(1-.999**t))+1e-8)
        if t in (100,250,batches):check[str(t)]=assess(w,C,mode,seed)
    q=dict(seed=seed,mode=mode,masked=masked,batches=batches,steps=batches*T*B,observed=int(obs),params=sum(v.size for v in w),seconds=time.perf_counter()-start,checkpoints=check)
    out.mkdir(parents=True,exist_ok=True);key=f'{mode}_{int(masked)}_s{seed}'
    (out/(key+'.json')).write_text(json.dumps(q,indent=2));np.savez_compressed(out/(key+'.npz'),W=w[0],U=w[1],C=C)
    f=check[str(batches)];print(key,'move',*[round(f[f'move_mse_g{g}'],4) for g in (0,4,12)],'direction',round(f['direction_g4'],4),'roll8',round(f['roll8'],4),'H2/H1',round(f['H2_success'],4),round(f['H1_success'],4),'s',round(q['seconds'],2),flush=True)
def selftest():
    w,C=init(0);a,o,m=stream(rng(0,202),True)
    loss,g=gradients(w,C,a,o,m,'temporal',credit=T)
    for j,v in enumerate(w):
        for idx in list(np.ndindex(v.shape))[:5]:
            old=v[idx];v[idx]=old+1e-6;up=gradients(w,C,a,o,m,'temporal',T)[0];v[idx]=old-1e-6;dn=gradients(w,C,a,o,m,'temporal',T)[0];v[idx]=old
            assert abs((up-dn)/2e-6-g[j][idx])<1e-7
    q=o.copy();q[~m]=999
    for mode in ('lift','local','temporal'):
        l,g=gradients(w,C,a,o,m,mode);ll,gg=gradients(w,C,a,q,m,mode)
        assert l==ll and all(np.array_equal(x,y) for x,y in zip(g,gg))
    s,pol,z=histories(w,C,'lift',0,4);assert np.allclose(z[::2],z[1::2]);assert np.all(pol[::2]==-pol[1::2])
    print('PASS full gradient, masked sample isolation, paired memoryless equality')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--seed',type=int,default=0);p.add_argument('--batches',type=int,default=500);p.add_argument('--out',default='hidden_pilot');p.add_argument('--selftest',action='store_true');p.add_argument('--mode',choices=['lift','local','temporal']);p.add_argument('--mask',type=int,choices=[0,1]);a=p.parse_args()
    if a.selftest:selftest()
    else:
        for mask in ([bool(a.mask)] if a.mask is not None else [False,True]):
            for mode in ([a.mode] if a.mode else ['lift','local','temporal']):run(a.seed,mode,mask,a.batches,Path(a.out))
