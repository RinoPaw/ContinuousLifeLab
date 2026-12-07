"""IIIg: empirical residence choice on the continuous loop."""
from .navigation import Navigator,run_nav
from .schedule import *
ARMS=("fixed20","fixed60","fixed120","random","cumulative","discounted")
DW=np.array([20,60,120])
CONDITIONS=("fast","slow","switch")
def recovery(condition):
    if condition=="fast":return np.full(N,75.)
    if condition=="slow":return np.full(N,300.)
    if condition=="switch":return np.tile(np.repeat([75.,300.],3000),2)
    raise ValueError(condition)

class Forager(Navigator):
    def __init__(self,arm,probe,rng):
        super().__init__("learned",probe)
        self.policy=arm;self.rng=rng;self.order=list(rng.permutation(3))
        self.count=np.zeros(3);self.total=np.zeros(3);self.idx=1
        self.visits=0;self.phase=0;self.reward=0.;self.nt=0;self.history=[]
    def pick(self,t):
        if self.policy.startswith("fixed"):
            self.idx=int(np.where(DW==int(self.policy[5:]))[0][0])
        elif self.policy=="random":self.idx=int(self.rng.integers(3))
        elif self.order:self.idx=int(self.order.pop(0))
        else:self.idx=int(np.argmax(self.total/np.maximum(self.count,.05)+.0005/np.sqrt(np.maximum(self.count,.05))))
        self.history.append([t,int(DW[self.idx]),-1.,0])
    def feedback(self,c,u):
        if self.start is not None and self.visits%4>=2:
            self.reward+=.05*max(0.,c)-env.BASAL-env.COST*u*u;self.nt+=1
    def action(self,t,o):
        vo,_,c,g=map(float,o)
        if 0<t<=20:
            self.xy+=self.prev_u*(vo-.7*self.prev_obs);self.xx+=self.prev_u**2
        if t==20:
            raw=self.xy/max(self.xx,1e-9)
            self.b=float(np.copysign(np.clip(abs(raw),.035,.12),raw))
        if t:
            pred=.7*self.v+(self.b if self.b is not None else 0.)*self.prev_u
            self.v=.75*pred+.25*vo;self.pos+=self.v
        self.prev_obs=vo
        if t<20:u=float(self.probe[t])
        else:
            offset=.55**2*g/max(c,.01)
            if self.anchor is None and c>.12 and abs(offset)<.9:
                self.anchor=self.pos+offset;self.start=t;self.phase=t;self.pick(t)
            if self.anchor is None:desired=.08
            else:
                dwell=int(DW[self.idx]);j=t-self.phase
                if j>=dwell+40:
                    self.anchor+=4.;self.visits+=1;self.phase=t;j=0
                    if self.visits%4==0:
                        if self.nt:
                            rate=self.reward/self.nt
                            if self.policy=="discounted":self.total*=.7;self.count*=.7
                            self.total[self.idx]+=rate;self.count[self.idx]+=1
                            self.history[-1][2:]=[rate,self.nt]
                        self.reward=0.;self.nt=0;self.pick(t);dwell=int(DW[self.idx])
                if j<dwell and c>.05 and abs(offset)<1.2:
                    self.anchor+=.1*np.clip(self.pos+offset-self.anchor,-.5,.5)
                    self.corrections+=1
                frac=lambda k:.5-.5*np.cos(np.pi*np.clip((k-dwell)/40,0,1))
                dest=self.anchor+4*frac(j);advance=4*(frac(j+1)-frac(j))
                desired=float(np.clip(.25*(dest-self.pos)+advance,-.16,.16))
            u=float(np.clip((desired-.7*self.v)/self.b,-.65,.65))
        self.prev_u=u;self.feedback(c,u)
        return u

def run_forage(seed,condition,lag,arm):
    ref.N=N
    _,p,eps,_=env.exogenous(seed,N)
    rng=ref.base.rng(seed,3014)
    x=(p[0,0]+rng.choice([2.,6.])+rng.uniform(-.15,.15))%8
    v=0.;e=env.ESET;r=np.ones(2);b=.075 if seed%2==0 else -.075
    tau=recovery(condition);regen=1-np.exp(-1/tau);q=deque([0.]*lag)
    nav=Forager(arm,ref.base.rng(seed,48033).choice([-.5,.5],size=20),ref.base.rng(seed,49031))
    rows=[]
    for t in range(N):
        o=ref.obs(x,v,e,r,p[t],eps[t])
        if arm=="oracle":
            u=float(control(x,v,b,target(t+1,p[t+1,0],60,40,True)))
        else:u=nav.action(t,o)
        x1,v1,e1,r1,i,c,d,spill,deficit=step(x,v,e,r,u,b,p[t+1],regen[t],q)
        rows.append([x,v,e,*r,u,x1,v1,e1,*r1,i,c,spill,deficit,-1,1,*o,d,sum(q)])
        x,v,e,r=x1,v1,e1,r1
        if e<=0:break
    return np.array(rows),np.array(nav.history).reshape(-1,4)

def audit_forage(tr,seed,condition,lag):
    ref.N=N
    m=ledger(tr,seed,recovery(condition)[:len(tr),None],lag)
    d=dict(zip(COLS,tr.T))
    net=d['delivered']-env.BASAL-d['motor']
    for k in range(4):
        start=k*3000+1500;end=(k+1)*3000
        m[f'phase{k}_net']=float(net[start:end].mean()) if len(net)>=end else None
    return m
