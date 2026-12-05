"""Approximate two-mode IMM: angular measurement approximation and Gaussian mixing.
Initial angle is known; initial velocity is uniform, moment-matched to a Gaussian.
No true mode input except in the privileged comparator.
"""
import numpy as np,json
from pathlib import Path
from bayes_context import generate
def wrap(x):return (x+np.pi)%(2*np.pi)-np.pi
def advance(mu,x,P,a,hazard,known=None):
    T=np.array([[1-hazard,hazard],[hazard,1-hazard]])
    mix=mu[:,:,None]*T[None,:,:];prior=mix.sum(1);mix/=np.maximum(prior[:,None,:],1e-300)
    xx=x.copy();xx[:,1,0]=xx[:,0,0]+wrap(xx[:,1,0]-xx[:,0,0]);mean=np.einsum('bij,bik->bjk',mix,xx)
    d=xx[:,:,None,:]-mean[:,None,:,:];cov=np.einsum('bij,bijuv->bjuv',mix,P[:,:,None,:,:]+d[:,:,:,:,None]*d[:,:,:,None,:])
    v=.97*mean[:,:,1]+.065*(a[:,None]-1)*np.array([1,-1]);cv=np.clip(v,-.42,.42)
    J=np.zeros((len(a),2,2,2));J[:,:,0,0]=1;J[:,:,0,1]=.97;J[:,:,1,1]=.97
    mean[:,:,0]+=cv;mean[:,:,1]=cv;cov=J@cov@J.transpose(0,1,3,2);cov[:,:,1,1]+=1e-8
    if known is not None:prior*=np.arange(2)[None,:]==known[:,None];prior/=prior.sum(1,keepdims=True)
    return prior,mean,cov
def predict(mu,x,P):
    a=x[:,:,0];r=np.exp(-.5*P[:,:,0,0]);return np.stack(((mu*r*np.cos(a)).sum(1),(mu*r*np.sin(a)).sum(1)),1)
def update(mu,x,P,o,visible):
    angle=np.arctan2(o[:,1],o[:,0]);res=wrap(angle[:,None]-x[:,:,0]);V=P[:,:,0,0]+.03**2
    logp=np.log(np.maximum(mu,1e-300))-.5*(res**2/V+np.log(V));logp-=logp.max(1,keepdims=True);post=np.exp(logp);post/=post.sum(1,keepdims=True)
    K=P[:,:,:,0]/V[:,:,None];nx=x+K*res[:,:,None];np_=P-K[:,:,:,None]*P[:,:,None,0,:];np_=(np_+np_.transpose(0,1,3,2))/2
    return np.where(visible[:,None],post,mu),np.where(visible[:,None,None],nx,x),np.where(visible[:,None,None,None],np_,P)
def run(seed,n=512,T=128,dwell=64):
    a,c,y,o,mask=generate(seed,'momentum',n,T,dwell);rows=[]
    for oracle in (False,True):
        mu=np.full((n,2),.5);x=np.zeros((n,2,2));x[:,:,0]=np.arctan2(y[0,:,1],y[0,:,0])[:,None];P=np.zeros((n,2,2,2));P[:,:,1,1]=.35**2/3
        if oracle:mu=np.eye(2)[c[0]]
        eall=[];roll=[];roll_hazard=[];conf=[];truth=[];strata=[];age=np.zeros(n,int);ages=[]
        for t in range(T):
            age=np.where(c[t+1]!=c[t],1,age+1);mu,x,P=advance(mu,x,P,a[t],1/dwell,c[t+1] if oracle else None)
            p=predict(mu,x,P);e=np.mean((p-y[t+1])**2,1);eall.extend(e);ages.extend(zip(age,e));strata.extend(zip(mu.max(1),e))
            mu,x,P=update(mu,x,P,o[t+1],mask[t+1]);assert np.isfinite(P).all() and np.allclose(mu.sum(1),1)
            conf.extend(mu[:,1]);truth.extend(c[t+1])
            if t in (23,47,71,95,119):
                m,z,S=mu.copy(),x.copy(),P.copy();mh,zh,Sh=m.copy(),z.copy(),S.copy()
                for h in range(1,9):
                    m,z,S=advance(m,z,S,a[t+h],1/dwell,c[t+h+1] if oracle else None);mh,zh,Sh=advance(mh,zh,Sh,a[t+h],1/dwell)
                roll.extend(np.mean((predict(m,z,S)-y[t+9])**2,1));roll_hazard.extend(np.mean((predict(mh,zh,Sh)-y[t+9])**2,1))
        cp=np.array(conf);truth=np.array(truth);ss=np.array(strata);ag=np.array(ages)
        q=dict(seed=seed,world='momentum',oracle=oracle,mse=float(np.mean(eall)),roll8=float(np.mean(roll)),roll8_future_unknown=float(np.mean(roll_hazard)),context_acc=float(np.mean((cp>=.5)==truth)),brier=float(np.mean((cp-truth)**2)),confidence_fraction=float(np.mean(np.maximum(cp,1-cp)>.9)))
        for label,sel in [('high',ss[:,0]>.9),('low',ss[:,0]<=.9)]:q[label+'_n']=int(sel.sum());q[label+'_mse']=float(ss[sel,1].mean()) if sel.any() else None
        for lo,hi in [(1,4),(5,8),(9,16),(17,32)]:q[f'age{lo}_{hi}']=float(ag[(ag[:,0]>=lo)&(ag[:,0]<=hi),1].mean())
        rows.append(q)
    return rows
if __name__=='__main__':
    rows=[q for s in range(3,8) for q in run(s)];Path(__file__).with_name('imm_results.json').write_text(json.dumps(rows,indent=2))
    for oracle in (False,True):
        rr=[q for q in rows if q['oracle']==oracle];print(oracle,{k:round(float(np.mean([q[k] for q in rr])),6) for k in rr[0] if k not in ('seed','world','oracle') and all(q[k] is not None for q in rr)})
