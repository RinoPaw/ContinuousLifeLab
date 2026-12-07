"""Privileged cyclic reference: constructive feasibility, not learning."""
from .delivery import *
from itertools import product
N=12000
DWELL=(10,20,30,40,50,60,80,100,120,160,200)
TRAVEL=(26,32,40,50,60,80)
CANDIDATES=list(product(DWELL,TRAVEL,("linear","cosine")))
def target(t,p0,dwell,travel,cosine):
    half=dwell+travel
    j=t%half
    frac=np.clip((j-dwell)/travel,0,1)
    frac=np.where(cosine,.5-.5*np.cos(np.pi*frac),frac)
    return (p0+4*((t//half)%2+frac))%8
def control(x,v,b,dest):
    dx=(dest-x+4)%8-4
    return np.clip((dx-.7*v)/b,-.65,.65)
def screen(seed,tau):
    _,p,_,_=env.exogenous(seed,N)
    rng=ref.base.rng(seed,3014)
    x0=(p[0,0]+rng.choice([2.,6.])+rng.uniform(-.15,.15))%8
    b=.075 if seed%2==0 else -.075
    d=np.array([c[0] for c in CANDIDATES]);s=np.array([c[1] for c in CANDIDATES]);co=np.array([c[2]=="cosine" for c in CANDIDATES])
    x=np.full(len(d),x0);v=np.zeros_like(x);r=np.ones((len(d),2))
    regen=1-np.exp(-1/tau);net=np.zeros_like(x)
    for t in range(N):
        u=control(x,v,b,target(t+1,p[t+1,0],d,s,co))
        x,v,_,r,i,c,_,_=env.transition(x,v,0,r,u,b,p[t+1],regen)
        if t>=N//2:net+=i-c-env.BASAL
    return net/(N//2)

def run_schedule(seed,tau,lag,candidate):
    ref.N=N
    _,p,eps,_=env.exogenous(seed,N)
    rng=ref.base.rng(seed,3014)
    x=(p[0,0]+rng.choice([2.,6.])+rng.uniform(-.15,.15))%8
    v=0.;e=env.ESET;r=np.ones(2);b=.075 if seed%2==0 else -.075
    regen=1-np.exp(-1/tau);q=deque([0.]*lag)
    dwell,travel,form=candidate;rows=[]
    for t in range(N):
        o=ref.obs(x,v,e,r,p[t],eps[t])
        dest=target(t+1,p[t+1,0],dwell,travel,form=="cosine")
        u=float(control(x,v,b,dest))
        x1,v1,e1,r1,i,c,d,spill,deficit=step(x,v,e,r,u,b,p[t+1],regen,q)
        rows.append([x,v,e,*r,u,x1,v1,e1,*r1,i,c,spill,deficit,-1,1,*o,d,sum(q)])
        x,v,e,r=x1,v1,e1,r1
        if e<=0:break
    return np.array(rows)

def ledger(trace,seed,tau,lag):
    ref.N=N
    m=audit(trace,seed,tau,lag)
    d=dict(zip(COLS,trace.T));n=len(trace)
    stock=env.STOCK*(d['R0']+d['R1'])
    stock1=env.STOCK*(d['next_R0']+d['next_R1'])
    renewal=stock1-stock+d['intake']
    pending0=np.r_[0.,d['pending'][:-1]]
    np.testing.assert_allclose(stock1+d['next_E']+d['pending']-stock-d['E']-pending0,renewal-env.BASAL-d['motor']-d['spill']+d['deficit'],atol=1e-10,rtol=1e-8)
    late=slice(N//2,None) if n==N else slice(0,0)
    m.update(renewal=float(renewal.sum()),spill=float(d['spill'].sum()),deficit=float(d['deficit'].sum()),late_net=float(np.mean(d['delivered'][late]-env.BASAL-d['motor'][late])) if n==N else None,late_acquisition_net=float(np.mean(d['intake'][late]-env.BASAL-d['motor'][late])) if n==N else None,late_reserve_min=float(d['next_E'][late].min()) if n==N else None,late_usable_delta=float(d['next_E'][-1]+d['pending'][-1]-d['E'][N//2]-pending0[N//2]) if n==N else None)
    return m
