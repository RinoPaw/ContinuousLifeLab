"""IIIa: causal macro-block credit and fixed history ablations."""
from .delivery import *
ARMS=("fixed20","history","credit","both","known_lag")
class Delay:
    def __init__(self):
        self.xx=np.zeros(11);self.xy=np.zeros(11);self.yy=0.;self.n=0
        self.c=deque(maxlen=11)
    def observe(self,c,y,valid):
        self.c.appendleft(c)
        x=np.zeros(11);x[:len(self.c)]=self.c
        if valid:
            self.xx+=x*x;self.xy+=x*y;self.yy+=y*y;self.n+=1
        gain=np.maximum(self.xy/(self.xx+.01),0)
        loss=self.yy-2*gain*self.xy+gain*gain*(self.xx+.01)
        return int(np.argmin(loss))

def run_credit(seed,tau,lag,arm):
    if arm=="fixed20":
        tr=run(seed,tau,lag,arm)
        return tr,np.empty((0,5))
    _,p,eps,_=env.exogenous(seed,ref.N)
    rng=ref.base.rng(seed,3014)
    x=(p[0,0]+rng.choice([2.,6.])+rng.uniform(-.15,.15))%8
    v=0.;e=env.ESET;r=np.ones(2);b=.075 if seed%2==0 else -.075
    regen=1-np.exp(-1/tau);q=deque([0.]*lag)
    jitter=ref.base.rng(seed,3013).random((ref.N,15))
    memory=arm in ("history","both");credit=arm in ("credit","both","known_lag")
    dim=ref.D+(21 if memory else 0)
    P=np.eye(dim)*4;w=np.zeros(dim)
    if memory:P[ref.D:,ref.D:]*=.125
    hist=np.zeros((2,3));last_change=0.;delay=Delay();ring=deque(maxlen=11)
    rows=[];log=[]
    for t in range(ref.N):
        o=ref.obs(x,v,e,r,p[t],eps[t])
        if t%20==0:
            F=ref.feat(np.broadcast_to(o,(15,4)),ref.AMP,ref.H)
            if memory:
                z=np.r_[hist.ravel(),np.clip(last_change,-1,1)]
                amp=ref.AMP[:,None]/.65
                extra=np.concatenate([np.broadcast_to(z,(15,7)),amp*z,amp**2*z],axis=1)/np.sqrt(7)
                F=np.concatenate([F,extra],axis=1)
            score=F@w+.12*np.sqrt(np.maximum(np.sum((F@P)*F,axis=1),0))+1e-9*jitter[t]
            k=5+int(np.argmax(score[5:10]));f=F[k];start=o[1]
            cost=conc=0.;valid=True
        u=ref.gate(o[1])*ref.AMP[k]
        x1,v1,e1,r1,i,c,d,spill,deficit=step(x,v,e,r,u,b,p[t+1],regen,q)
        rows.append([x,v,e,*r,u,x1,v1,e1,*r1,i,c,spill,deficit,k,20,*o,d,sum(q)])
        if memory:
            z=np.array([np.clip(o[2],0,1.5),np.clip(o[3],-1.5,1.5),np.clip(4*o[0],-1,1)])
            hist+=np.array([1-np.exp(-1/20),1-np.exp(-1/100)])[:,None]*(z-hist)
        cost+=env.COST*u*u;conc+=max(0.,o[2])
        end=e1+eps[t+1,1];valid=valid and .03<o[1]<1.97 and .03<end<1.97
        if (t+1)%20==0:
            last_change=end-start;target=last_change;feat=f;selected=0;update=True
            if credit:
                y=target+20*env.BASAL+cost
                estimate=delay.observe(conc/20,y,valid)
                selected=lag//20 if arm=="known_lag" else estimate
                ring.appendleft((f,cost))
                update=valid and selected<len(ring)
                if update:feat,oldcost=ring[selected];target=y-20*env.BASAL-oldcost
                log.append([t+1,selected,estimate,int(update),int(valid)])
            if update:
                pf=P@feat;den=1+feat@pf
                w+=pf*(target-feat@w)/den;P-=np.outer(pf,pf)/den
        x,v,e,r=x1,v1,e1,r1
        if e<=0:break
    return np.array(rows),np.array(log).reshape(-1,5)
