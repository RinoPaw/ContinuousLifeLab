"""Known dynamics references: exact 16-state HMM conditional on clean initial angle.
Independent diagnostic streams, not the original RNN probes.
"""
import numpy as np, json
from pathlib import Path
from itertools import product
ST=np.array(list(product(range(4),(-1,1),range(2))))
def matrices(hazard):
    M=np.zeros((3,16,16)); idx={tuple(s):i for i,s in enumerate(ST)}
    for a in range(3):
        for i,(k,m,c) in enumerate(ST):
            for b in range(2):
                aa=1-a if b and a<2 else a
                kk=(k+m)%4 if aa==2 else k; mm=-m if aa==1 else m
                M[a,i,idx[kk,mm,b]]=1-hazard if c==b else hazard
    return M
def hmm_advance(p,a,M,known=None):
    q=np.einsum('bi,bij->bj',p,M[a])
    if known is not None:q*=ST[:,2][None,:]==known[:,None];q/=q.sum(1,keepdims=True)
    return q
def generate(seed,world,n=512,T=128,dwell=64):
    r=np.random.default_rng(seed);a=r.integers(3,size=(T,n));c=np.empty((T+1,n),int);c[0]=r.integers(2,size=n)
    theta=r.uniform(-np.pi,np.pi,n);v=r.choice([-1.,1.],n) if world=='polarity' else r.uniform(-.35,.35,n)
    y=[np.stack((np.cos(theta),np.sin(theta)),1)];mask=np.ones((T+1,n),bool)
    for j in range(n):
        t=5
        while t<=T:
            t+=r.integers(5,10);k=r.integers(1,5);mask[t:t+k,j]=False;t+=k
    for t in range(T):
        c[t+1]=c[t]^(r.random(n)<1/dwell);aa=np.where(c[t+1]&(a[t]<2),1-a[t],a[t]) if world=='polarity' else np.where(c[t+1],2-a[t],a[t])
        if world=='polarity':theta=theta+np.where(aa==2,v*np.pi/2,0);v=np.where(aa==1,-v,v)
        else:v=np.clip(.97*v+.065*(aa-1),-.42,.42);theta+=v
        y.append(np.stack((np.cos(theta),np.sin(theta)),1))
    y=np.array(y);o=y+r.normal(0,.03,y.shape);o[0]=y[0]
    return a,c,y,o,mask
def run_hmm(seed,n=512,T=128,dwell=64):
    a,c,y,o,mask=generate(seed,'polarity',n,T,dwell);M=matrices(1/dwell);theta=np.arctan2(y[0,:,1],y[0,:,0]);ang=theta[:,None]+ST[:,0]*np.pi/2;pos=np.stack((np.cos(ang),np.sin(ang)),2)
    rows=[]
    for oracle in (False,True):
        p=np.broadcast_to((ST[:,0]==0)/4.,(n,16)).copy();errs=[];roll=[];roll_hazard=[];conf=[];truth=[];age=np.zeros(n,int);trans=[];strata=[]
        if oracle:p*=ST[:,2]==c[0,:,None];p/=p.sum(1,keepdims=True)
        for t in range(T):
            age=np.where(c[t+1]!=c[t],1,age+1)
            prior=hmm_advance(p,a[t],M,c[t+1] if oracle else None);pred=np.einsum('bi,bid->bd',prior,pos);e=np.mean((pred-y[t+1])**2,1);errs.extend(e);trans.extend(zip(age,e))
            cp=prior[:,ST[:,2]==1].sum(1);confidence=np.maximum(cp,1-cp);strata.extend(zip(confidence,e,a[t]))
            ll=-np.sum((pos-o[t+1,:,None,:])**2,2)/(2*.03**2);ll[~mask[t+1]]=0.;logp=np.log(np.maximum(prior,1e-300))+ll;logp-=logp.max(1,keepdims=True);p=np.exp(logp);p/=p.sum(1,keepdims=True)
            cp=p[:,ST[:,2]==1].sum(1);conf.extend(cp);truth.extend(c[t+1])
            if t in (23,47,71,95,119):
                q=p.copy();qh=p.copy()
                for h in range(1,9):
                    q=hmm_advance(q,a[t+h],M,c[t+h+1] if oracle else None);qh=hmm_advance(qh,a[t+h],M)
                roll.extend(np.mean((np.einsum('bi,bid->bd',q,pos)-y[t+9])**2,1));roll_hazard.extend(np.mean((np.einsum('bi,bid->bd',qh,pos)-y[t+9])**2,1))
        cp=np.array(conf);truth=np.array(truth);tr=np.array(trans);ss=np.array(strata);move=ss[:,2]==2
        q=dict(seed=seed,world='polarity',oracle=oracle,mse=float(np.mean(errs)),roll8=float(np.mean(roll)),roll8_future_unknown=float(np.mean(roll_hazard)),context_acc=float(np.mean((cp>=.5)==truth)),brier=float(np.mean((cp-truth)**2)),confidence_fraction=float(np.mean(np.maximum(cp,1-cp)>.9)))
        for k,sel in [('high',move&(ss[:,0]>.9)),('low',move&(ss[:,0]<=.9))]:q[k+'_move_n']=int(sel.sum());q[k+'_move_mse']=float(ss[sel,1].mean()) if sel.any() else None
        for lo,hi in [(1,4),(5,8),(9,16),(17,32)]:q[f'age{lo}_{hi}']=float(tr[(tr[:,0]>=lo)&(tr[:,0]<=hi),1].mean())
        rows.append(q)
    return rows
def selftest():
    M=matrices(1/64);assert np.allclose(M.sum(2),1);p=np.zeros((1,16));p[0,0]=1
    assert np.allclose(hmm_advance(p,np.array([2]),M).sum(1),1)
    q=hmm_advance(p,np.array([2]),M,np.array([0]));assert np.count_nonzero(q)==1 and ST[q.argmax(),0]==3
    print('PASS stochastic transitions and known-mode movement')
if __name__=='__main__':
    selftest();rows=[q for s in range(3,8) for q in run_hmm(s)];Path(__file__).with_name('bayes_results.json').write_text(json.dumps(rows,indent=2))
    for oracle in (False,True):
        rr=[q for q in rows if q['oracle']==oracle];print(oracle,{k:round(float(np.mean([q[k] for q in rr])),6) for k in rr[0] if k not in ('seed','world','oracle') and all(q[k] is not None for q in rr)})
