"""IIId: credit x effort factorial on the unchanged physical loop."""
from .motor import run_motor
from .credit import Delay
from .delivery import *
ARMS=("archived_low","immediate_full","immediate_low","credit_full","credit_low","immediate_adaptive","credit_adaptive")
N=6000
def run_effort(seed,tau,lag,arm):
    ref.N=N
    if arm=="archived_low":
        t,_=run_motor(seed,tau,lag,"credit_low")
        return t,np.empty((0,3))
    _,p,eps,_=env.exogenous(seed,N)
    rng=ref.base.rng(seed,3014)
    x=(p[0,0]+rng.choice([2.,6.])+rng.uniform(-.15,.15))%8
    v=0.;e=env.ESET;r=np.ones(2);b=.075 if seed%2==0 else -.075
    regen=1-np.exp(-1/tau);q=deque([0.]*lag)
    jitter=ref.base.rng(seed,3013).random((N,15))
    eta=ref.base.rng(seed,44033).choice([-.08,.08],size=N)
    adaptive=arm.endswith("adaptive");credit=arm.startswith("credit")
    amp=np.r_[ref.A,-.1625,.1625] if adaptive else ref.A
    physical=amp*(.5 if arm.endswith("low") else 1.)
    P=np.eye(ref.D)*4;w=np.zeros(ref.D);delay=Delay();ring=deque(maxlen=11)
    rows=[];log=[]
    for t in range(N):
        o=ref.obs(x,v,e,r,p[t],eps[t])
        if t%20==0:
            F=ref.feat(np.broadcast_to(o,(len(amp),4)),amp,20)
            score=F@w+.12*np.sqrt(np.maximum(np.sum((F@P)*F,axis=1),0))+1e-9*jitter[t,5:5+len(amp)]
            k=int(np.argmax(score));f=F[k];start=o[1];cost=conc=0.;valid=True
        u=ref.gate(o[1])*physical[k]+eta[t]
        x1,v1,e1,r1,i,c,d,spill,deficit=step(x,v,e,r,u,b,p[t+1],regen,q)
        rows.append([x,v,e,*r,u,x1,v1,e1,*r1,i,c,spill,deficit,k+5,20,*o,d,sum(q)])
        cost+=env.COST*u*u;conc+=max(0.,o[2])
        end=e1+eps[t+1,1];valid=valid and .03<o[1]<1.97 and .03<end<1.97
        if (t+1)%20==0:
            y=end-start+20*env.BASAL+cost
            selected=delay.observe(conc/20,y,valid)
            ring.appendleft((f,cost))
            j=selected if credit else 0
            if valid and j<len(ring):
                feat,oldcost=ring[j];target=y-20*env.BASAL-oldcost
                pf=P@feat;den=1+feat@pf
                w+=pf*(target-feat@w)/den;P-=np.outer(pf,pf)/den
            log.append([t+1,physical[k],start])
        x,v,e,r=x1,v1,e1,r1
        if e<=0:break
    return np.array(rows),np.array(log).reshape(-1,3)
