"""IIIb: learned sensory dynamics and estimated energy arrivals."""
from .credit import Delay,run_credit
from .delivery import *
ARMS=("fixed20","credit","sensory_single","reserve","reserve_uniform","reserve_known_lag")
class Transit:
    def __init__(self,arm):
        self.arm=arm;self.delay=Delay();self.hist=deque(maxlen=10)
        self.xx=.01;self.xy=.005;self.dist=np.eye(11)[0];self.gain=.5
        if arm=="reserve_uniform":self.dist=np.ones(11)/11
    def receive(self,c,y,valid,known=None):
        idx=self.delay.observe(c,y,valid)
        if self.arm=="reserve_uniform":
            proxy=sum(self.delay.c)/11
            if valid:self.xx+=proxy*proxy;self.xy+=proxy*y
            self.gain=float(np.clip(self.xy/self.xx,0,2))
        else:
            k=idx if known is None else known
            self.dist=np.eye(11)[k]
            self.gain=float(np.clip((self.delay.xy[k]+.005)/(self.delay.xx[k]+.01),0,2))
        self.hist.appendleft(c)
        return idx
    def pending(self,history):
        return self.gain*sum(self.dist[k]*sum(history[:k]) for k in range(1,11))

def features(o,amps):
    return ref.feat(o,amps,20)[...,:39]
def predicted(o,amp,W):
    F=features(o,amp)
    z=F@W
    nxt=o.copy()
    nxt[:,0]=np.clip(o[:,0]+z[:,0],-.3,.3)
    nxt[:,2]=np.clip(o[:,2]+z[:,1],0,1.5)
    nxt[:,3]=np.clip(o[:,3]+z[:,2],-1.5,1.5)
    c=np.clip(o[:,2]+z[:,3],0,1.5)
    cost=20*env.COST*(ref.gate(o[:,1])*amp)**2
    return nxt,c,cost,F

def choose(o,W,P,tr,arm,jitter):
    amp=ref.A
    state=np.broadcast_to(o,(5,4)).copy()
    nxt,c,cost,F=predicted(state,amp,W)
    bonus=.12*np.sqrt(np.maximum(np.sum((F@P)*F,axis=1),0))*tr.gain
    if arm=="sensory_single":
        return int(np.argmax(tr.gain*c-cost-20*env.BASAL+bonus+jitter))
    history=np.zeros((10,5));old=list(tr.hist)
    history[:len(old)]=np.array(old)[:,None]
    ee=state[:,1].copy();low=ee.copy()
    for j in range(11):
        if j:
            nxt,c,cost,F=predicted(state,np.zeros(5),W)
        arrivals=tr.gain*(tr.dist[0]*c+tr.dist[1:]@history)
        raw=ee+arrivals-20*env.BASAL-cost
        low=np.minimum(low,raw);ee=np.clip(raw,0,env.EMAX)
        history=np.vstack([c,history[:9]])
        state=nxt;state[:,1]=ee
    pending=tr.gain*(np.cumsum(history,axis=0)*tr.dist[1:,None]).sum(axis=0)
    return int(np.argmax(ee+pending+.5*low-100*(low<=0)+bonus+jitter))

def run_reserve(seed,tau,lag,arm):
    if arm in ("fixed20","credit"):
        tr,_=run_credit(seed,tau,lag,arm)
        return tr,np.empty((0,5))
    _,p,eps,_=env.exogenous(seed,ref.N)
    rng=ref.base.rng(seed,3014)
    x=(p[0,0]+rng.choice([2.,6.])+rng.uniform(-.15,.15))%8
    v=0.;e=env.ESET;r=np.ones(2);b=.075 if seed%2==0 else -.075
    regen=1-np.exp(-1/tau);q=deque([0.]*lag)
    jitter=ref.base.rng(seed,3013).random((ref.N,15))
    transit=Transit(arm);P=np.eye(39)*4;W=np.zeros((39,4))
    rows=[];log=[]
    for t in range(ref.N):
        o=ref.obs(x,v,e,r,p[t],eps[t])
        if t%20==0:
            k=choose(o,W,P,transit,arm,1e-9*jitter[t,5:10])+5
            f=features(o,ref.AMP[k]);start=o.copy()
            cost=conc=0.;valid=True
        u=ref.gate(o[1])*ref.AMP[k]
        x1,v1,e1,r1,i,c,d,spill,deficit=step(x,v,e,r,u,b,p[t+1],regen,q)
        rows.append([x,v,e,*r,u,x1,v1,e1,*r1,i,c,spill,deficit,k,20,*o,d,sum(q)])
        obs1=ref.obs(x1,v1,e1,r1,p[t+1],eps[t+1])
        conc+=max(0.,o[2]);cost+=env.COST*u*u
        valid=valid and .03<o[1]<1.97 and .03<obs1[1]<1.97
        if (t+1)%20==0:
            avg=conc/20
            y=np.r_[obs1[[0,2,3]]-start[[0,2,3]],avg-start[2]]
            pf=P@f;den=1+f@pf;W+=np.outer(pf,y-f@W)/den;P-=np.outer(pf,pf)/den
            idx=transit.receive(avg,obs1[1]-start[1]+20*env.BASAL+cost,valid,lag//20 if arm=="reserve_known_lag" else None)
            pending=transit.pending(list(transit.hist))
            log.append([t+1,idx,transit.gain,pending,int(valid)])
        x,v,e,r=x1,v1,e1,r1
        if e<=0:break
    return np.array(rows),np.array(log).reshape(-1,5)
