"""IIIi: causal noisy cost cue and reserve-sensitive commitment."""
from .context_forage import Agent,OPTIONS
from .schedule import *
ARMS=("mapping","reset","bank","reset_interrupt","bank_interrupt")
def phases(seed,pressure):
    rng=ref.base.rng(seed,51031)
    starts=np.r_[0,np.cumsum(rng.integers(1800,2201,5)),N]
    regime=np.searchsorted(starts[1:],np.arange(N),side="right")%2
    load=np.zeros(N)
    for t in starts[1:-1]:load[t:t+200]=pressure
    noise=np.exp(.9*ref.base.rng(seed,51032).normal(size=N)-.405)
    return starts,regime,load,noise
class StressAgent(Agent):
    def __init__(self,arm,probe):
        super().__init__(arm.split("_")[0],probe)
        self.interrupt=arm=="mapping" or arm.endswith("_interrupt")
        self.logcost=np.log(.003);self.group_visits=0
        self.breaks=0
    def paid(self,bill,u,c):
        if abs(u)>.03:
            self.logcost=.8*self.logcost+.2*(np.log(bill/(u*u))+.405)
            if self.logcost>np.log(.018):self.cue=1
            elif self.logcost<np.log(.01):self.cue=0
        if self.start is not None:
            self.mixed|=self.cue!=self.key
            self.reward+=.05*max(0.,c)-env.BASAL-bill;self.nt+=1
    def action(self,t,o,priv=None):
        vo,energy,c,g=map(float,o)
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
                    self.anchor+=4.;self.visits+=1;self.group_visits+=1;self.phase=t;j=0
                    early=self.interrupt and self.group_visits==1 and self.cue!=self.key and energy<1.25
                    if self.group_visits==2 or early:
                        self.breaks+=int(early);self.group_visits=0
                        self.complete();self.pick(t,priv);dwell,travel=OPTIONS[self.idx]
                if j<dwell and c>.05 and abs(offset)<1.2:
                    self.anchor+=.1*np.clip(self.pos+offset-self.anchor,-.5,.5);self.corrections+=1
                frac=lambda k:.5-.5*np.cos(np.pi*np.clip((k-dwell)/travel,0,1))
                dest=self.anchor+4*frac(j);advance=4*(frac(j+1)-frac(j))
                desired=float(np.clip(.25*(dest-self.pos)+advance,-.16,.16))
            u=float(np.clip((desired-.7*self.v)/self.b,-.65,.65))
        self.prev_u=u
        return u

PCOLS=COLS+["load","sensed_cost","cue"]
def run_pressure(seed,arm,pressure,lag=180):
    ref.N=N
    starts,regime,load,noise=phases(seed,pressure)
    _,p,eps,_=env.exogenous(seed,N)
    rng=ref.base.rng(seed,3014)
    x=(p[0,0]+rng.choice([2.,6.])+rng.uniform(-.15,.15))%8
    v=0.;e=env.ESET;r=np.ones(2);b=.075 if seed%2==0 else -.075
    q=deque([0.]*lag)
    a=StressAgent(arm,ref.base.rng(seed,48033).choice([-.5,.5],size=20))
    rows=[]
    for t in range(N):
        tau,coef=(300.,.003) if regime[t]==0 else (75.,.06)
        o=ref.obs(x,v,e,r,p[t],eps[t])
        u=a.action(t,o,int(regime[t]) if arm=="mapping" else None)
        x1,v1,_,r1,i,_,_,_=env.transition(x,v,e,r,u,b,p[t+1],1-np.exp(-1/tau))
        c=coef*u*u;bill=c*noise[t]
        d=q.popleft();q.append(float(i))
        raw=e+d-env.BASAL-load[t]-c
        e1=float(np.clip(raw,0,env.EMAX));spill=max(raw-env.EMAX,0);deficit=max(-raw,0)
        a.paid(bill,u,o[2])
        rows.append([x,v,e,*r,u,x1,v1,e1,*r1,i,c,spill,deficit,a.idx,1,*o,d,sum(q),load[t],bill,a.cue])
        x,v,e,r=x1,v1,e1,r1
        if e<=0:break
    return np.array(rows),np.array(a.history).reshape(-1,7)

def audit_pressure(tr,seed,pressure,lag=180):
    d=dict(zip(PCOLS,tr.T));n=len(tr);assert n and np.isfinite(tr).all()
    starts,regime,load,noise=phases(seed,pressure)
    tau=np.where(regime[:n]==0,300.,75.);coef=np.where(regime[:n]==0,.003,.06)
    eq=lambda x,y:np.testing.assert_allclose(x,y,atol=1e-10,rtol=1e-8)
    eq(d["load"],load[:n]);eq(d["motor"],coef*d["u"]**2);eq(d["sensed_cost"],d["motor"]*noise[:n])
    eq(d["next_E"]-d["E"],d["delivered"]-env.BASAL-d["load"]-d["motor"]-d["spill"]+d["deficit"])
    eq(d["pending"],np.cumsum(d["intake"]-d["delivered"]))
    eq(d["delivered"],np.r_[np.zeros(lag),d["intake"]][:n])
    for key in ("x","v","E","R0","R1"):eq(d["next_"+key][:-1],d[key][1:])
    eq(d["next_v"],.7*d["v"]+(.075 if seed%2==0 else -.075)*d["u"])
    eq(d["next_x"],(d["x"]+d["next_v"])%env.SIZE)
    _,p,_,_=env.exogenous(seed,N)
    r=np.column_stack([d["R0"],d["R1"]]);nr=np.column_stack([d["next_R0"],d["next_R1"]])
    dx=(d["next_x"][:,None]-p[1:n+1]+env.SIZE/2)%env.SIZE-env.SIZE/2
    take=np.minimum(env.STOCK*r,env.INTAKE*r*np.exp(-.5*(dx/env.WIDTH)**2))
    eq(d["intake"],take.sum(1));eq(nr,1-(1-(r-take/env.STOCK))*np.exp(-1/tau[:,None]))
    renewal=env.STOCK*(nr-r).sum(1)+d["intake"]
    eq(env.STOCK*(nr-r).sum(1)+d["next_E"]-d["E"]+d["pending"]-np.r_[0.,d["pending"][:-1]],renewal-env.BASAL-d["load"]-d["motor"]-d["spill"]+d["deficit"])
    assert (d["next_E"][:-1]>0).all() and (n==N or d["next_E"][-1]==0)
    assert np.max(abs(d["u"]))<=.65+1e-12
    assert ((r>=0)&(r<=1)).all() and ((nr>=0)&(nr<=1)).all()
    return metrics(d,starts,regime)

def metrics(d,starts,regime):
    n=len(d["next_E"])
    reserve=np.zeros(N);reserve[:n]=d["next_E"]
    wrong=np.ones(N);wrong[:n]=(d["choice"]!=regime[:n])
    net=d["delivered"]-env.BASAL-d["load"]-d["motor"]
    acq=d["intake"]-env.BASAL-d["load"]-d["motor"]
    m=dict(steps=n,survived=int(n==N and reserve[-1]>0),minimum=float(reserve.min()),final=float(reserve[-1]),net=float(net.sum()))
    windows=[slice(int(t),int(t)+600) for t in starts[2:-1]]
    m["burden"]=float(np.mean([np.maximum(0,.5-reserve[s]).mean() for s in windows]))
    m["wrong"]=float(np.mean([wrong[s].mean() for s in windows]))
    m["rec_min"]=float(np.mean([reserve[s].min() for s in windows]))
    m["rec_net"]=float(np.mean([net[s].mean() for s in windows])) if n>=starts[-2]+600 else None
    m["rec_acq"]=float(np.mean([acq[s].mean() for s in windows])) if n>=starts[-2]+600 else None
    for k,end in enumerate(starts[1:]):
        m[f"phase{k}_net"]=float(net[end-1000:end].mean()) if n>=end else None
    return m
