"""IIIf: causal local path integration with supplied schedule."""
from .schedule import *
ARMS=("exact","current","odometry","anchored","learned")
class Navigator:
    def __init__(self,arm,probe,known_gain=None):
        self.arm=arm;self.probe=probe;self.b=known_gain;self.v=0.;self.pos=0.;self.anchor=None;self.start=None
        self.prev_u=0.;self.prev_obs=0.;self.xy=0.;self.xx=0.;self.corrections=0
    def action(self,t,o):
        vo,_,c,g=map(float,o)
        if 0<t<=20:
            self.xy+=self.prev_u*(vo-.7*self.prev_obs);self.xx+=self.prev_u**2
        if t==20 and self.arm=="learned":
            raw=self.xy/max(self.xx,1e-9)
            self.b=float(np.copysign(np.clip(abs(raw),.035,.12),raw))
        if t:
            pred=.7*self.v+(self.b if self.b is not None else 0.)*self.prev_u
            self.v=.75*pred+.25*vo
            self.pos+=self.v
        self.prev_obs=vo
        if t<20:
            u=float(self.probe[t])
        else:
            offset=.55**2*g/max(c,.01)
            if self.anchor is None and c>.12 and abs(offset)<.9:
                self.anchor=self.pos+offset;self.start=t
            if self.anchor is None:desired=.08
            else:
                j=(t-self.start)%100
                if j==0 and t>self.start:self.anchor+=4.
                if j<60 and self.arm!="odometry" and c>.05 and abs(offset)<1.2:
                    self.anchor+=.1*np.clip(self.pos+offset-self.anchor,-.5,.5);self.corrections+=1
                frac=lambda k:.5-.5*np.cos(np.pi*np.clip((k-60)/40,0,1))
                dest=self.anchor+4*frac(j);advance=4*(frac(j+1)-frac(j))
                desired=float(np.clip(.25*(dest-self.pos)+advance,-.16,.16))
            u=float(np.clip((desired-.7*self.v)/self.b,-.65,.65))
        self.prev_u=u
        return u

def run_nav(seed,tau,lag,arm):
    ref.N=N
    if arm=="exact":return run_schedule(seed,tau,lag,(60,40,"cosine")),np.empty((0,5))
    _,p,eps,_=env.exogenous(seed,N)
    rng=ref.base.rng(seed,3014)
    x=(p[0,0]+rng.choice([2.,6.])+rng.uniform(-.15,.15))%8
    v=0.;e=env.ESET;r=np.ones(2);b=.075 if seed%2==0 else -.075
    regen=1-np.exp(-1/tau);q=deque([0.]*lag)
    probe=ref.base.rng(seed,48033).choice([-.5,.5],size=20)
    nav=Navigator(arm,probe,None if arm=="learned" else b)
    rows=[];log=[]
    for t in range(N):
        o=ref.obs(x,v,e,r,p[t],eps[t])
        if arm=="current":u=float(control(x,v,b,target(t+1,p[t,0],60,40,True)))
        else:
            u=nav.action(t,o)
            log.append([t,nav.b if nav.b is not None else 0.,nav.pos,nav.start if nav.start is not None else -1,nav.corrections])
        x1,v1,e1,r1,i,c,d,spill,deficit=step(x,v,e,r,u,b,p[t+1],regen,q)
        rows.append([x,v,e,*r,u,x1,v1,e1,*r1,i,c,spill,deficit,-1,1,*o,d,sum(q)])
        x,v,e,r=x1,v1,e1,r1
        if e<=0:break
    return np.array(rows),np.array(log).reshape(-1,5)
