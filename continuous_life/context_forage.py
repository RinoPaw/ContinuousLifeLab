"""IIIh: observable cost context and retained empirical policy values."""
from .navigation import Navigator
from .schedule import *
ARMS=("fixedA","fixedB","mapping","pooled","reset","bank")
OPTIONS=((60,40),(200,60))
def context(t):return (t//3000)%2
def physics(t):return (300.,.003) if context(t)==0 else (75.,.06)
class Agent(Navigator):
    def __init__(self,arm,probe):
        super().__init__("learned",probe)
        self.policy=arm;self.cue=0;self.phase=0;self.visits=0;self.idx=0
        self.n=np.zeros((2,2));self.total=np.zeros((2,2));self.key=0
        self.reward=0.;self.nt=0;self.mixed=False;self.history=[]
    def pick(self,t,priv=None):
        cue=self.cue
        if self.policy=="reset" and cue!=self.key:self.n[:]=0;self.total[:]=0
        self.key=cue
        slot=cue if self.policy=="bank" else 0
        if self.policy=="fixedA":self.idx=0
        elif self.policy=="fixedB":self.idx=1
        elif self.policy=="mapping":self.idx=priv
        else:
            n=self.n[slot];unseen=np.flatnonzero(n==0)
            self.idx=int(unseen[0]) if len(unseen) else int(np.argmax(self.total[slot]/n+.0001/np.sqrt(n)))
        self.history.append([t,cue,self.idx,self.n[slot,self.idx],0.,0,0])
    def paid(self,cost,u,c):
        if abs(u)>.01:self.cue=int(cost/(u*u)>.02)
        if self.start is not None:
            self.mixed|=self.cue!=self.key
            self.reward+=.05*max(0.,c)-env.BASAL-cost;self.nt+=1
    def complete(self):
        if not self.nt:return
        rate=self.reward/self.nt;valid=not self.mixed
        self.history[-1][4:]=[rate,self.nt,int(valid)]
        if valid:
            slot=self.key if self.policy=="bank" else 0
            self.n[slot,self.idx]+=1;self.total[slot,self.idx]+=rate
        self.reward=0.;self.nt=0;self.mixed=False
    def action(self,t,o,priv=None):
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
                self.anchor=self.pos+offset;self.start=t;self.phase=t;self.pick(t,priv)
            if self.anchor is None:desired=.08
            else:
                dwell,travel=OPTIONS[self.idx];j=t-self.phase
                if j>=dwell+travel:
                    self.anchor+=4.;self.visits+=1;self.phase=t;j=0
                    if self.visits%2==0:
                        self.complete();self.pick(t,priv);dwell,travel=OPTIONS[self.idx]
                if j<dwell and c>.05 and abs(offset)<1.2:
                    self.anchor+=.1*np.clip(self.pos+offset-self.anchor,-.5,.5)
                    self.corrections+=1
                frac=lambda k:.5-.5*np.cos(np.pi*np.clip((k-dwell)/travel,0,1))
                dest=self.anchor+4*frac(j);advance=4*(frac(j+1)-frac(j))
                desired=float(np.clip(.25*(dest-self.pos)+advance,-.16,.16))
            u=float(np.clip((desired-.7*self.v)/self.b,-.65,.65))
        self.prev_u=u
        return u

def run_context(seed,arm,lag=180):
    ref.N=N
    _,p,eps,_=env.exogenous(seed,N)
    rng=ref.base.rng(seed,3014)
    x=(p[0,0]+rng.choice([2.,6.])+rng.uniform(-.15,.15))%8
    v=0.;e=env.ESET;r=np.ones(2);b=.075 if seed%2==0 else -.075
    q=deque([0.]*lag)
    a=Agent(arm,ref.base.rng(seed,48033).choice([-.5,.5],size=20))
    rows=[]
    for t in range(N):
        tau,coef=physics(t)
        o=ref.obs(x,v,e,r,p[t],eps[t])
        u=a.action(t,o,context(t) if arm=="mapping" else None)
        x1,v1,_,r1,i,_,_,_=env.transition(x,v,e,r,u,b,p[t+1],1-np.exp(-1/tau))
        c=coef*u*u
        if q:d=q.popleft();q.append(float(i))
        else:d=float(i)
        raw=e+d-env.BASAL-c
        e1=float(np.clip(raw,0,env.EMAX));spill=max(raw-env.EMAX,0);deficit=max(-raw,0)
        rows.append([x,v,e,*r,u,x1,v1,e1,*r1,i,c,spill,deficit,a.idx,1,*o,d,sum(q)])
        a.paid(c,u,o[2]);x,v,e,r=x1,v1,e1,r1
        if e<=0:break
    return np.array(rows),np.array(a.history).reshape(-1,7)

def audit_context(tr,seed,lag=180):
    d=dict(zip(COLS,tr.T));n=len(tr);assert n and np.isfinite(tr).all()
    tau,coef=np.array([physics(t) for t in range(n)]).T
    eq=lambda x,y:np.testing.assert_allclose(x,y,atol=1e-10,rtol=1e-8)
    eq(d["next_E"]-d["E"],d["delivered"]-env.BASAL-d["motor"]-d["spill"]+d["deficit"])
    eq(d["pending"],np.cumsum(d["intake"]-d["delivered"]))
    eq(d["delivered"],np.r_[np.zeros(lag),d["intake"]][:n])
    for key in ("x","v","E","R0","R1"):eq(d["next_"+key][:-1],d[key][1:])
    eq(d["next_v"],.7*d["v"]+(.075 if seed%2==0 else -.075)*d["u"])
    eq(d["next_x"],(d["x"]+d["next_v"])%env.SIZE)
    eq(d["motor"],coef*d["u"]**2)
    _,p,_,_=env.exogenous(seed,N)
    r=np.column_stack([d["R0"],d["R1"]])
    dx=(d["next_x"][:,None]-p[1:n+1]+env.SIZE/2)%env.SIZE-env.SIZE/2
    take=np.minimum(env.STOCK*r,env.INTAKE*r*np.exp(-.5*(dx/env.WIDTH)**2))
    eq(d["intake"],take.sum(1))
    next_r=np.column_stack([d["next_R0"],d["next_R1"]])
    eq(next_r,1-(1-(r-take/env.STOCK))*np.exp(-1/tau[:,None]))
    renewal=env.STOCK*(next_r-r).sum(1)+d["intake"]
    eq(env.STOCK*(next_r-r).sum(1)+d["next_E"]-d["E"]+d["pending"]-np.r_[0.,d["pending"][:-1]],renewal-env.BASAL-d["motor"]-d["spill"]+d["deficit"])
    assert (d["next_E"][:-1]>0).all() and (n==N or d["next_E"][-1]==0)
    assert np.max(abs(d["u"]))<=.65+1e-12
    assert ((r>=0)&(r<=1)).all() and ((next_r>=0)&(next_r<=1)).all()
    net=d["delivered"]-env.BASAL-d["motor"]
    m=dict(steps=n,survived=int(n==N and d["next_E"][-1]>0),min_energy=float(d["next_E"].min()),final=float(d["next_E"][-1]),motor=float(d["motor"].sum()),intake=float(d["intake"].sum()),net=float(net.sum()),spill=float(d["spill"].sum()),renewal=float(renewal.sum()),pending=float(d["pending"][-1]))
    for k in range(4):
        m[f"phase{k}_net"]=float(net[k*3000+1500:(k+1)*3000].mean()) if n>=(k+1)*3000 else None
    return m
