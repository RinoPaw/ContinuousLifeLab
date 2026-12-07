"""Versioned 9B extension: real energy delivery lag."""
from .reference import ref, env, np
from collections import deque

def step(x,v,e,r,u,b,p,regen,queue):
    x1,v1,_,r1,i,c,_,_=env.transition(x,v,e,r,u,b,p,regen)
    if queue:
        delivered=queue.popleft();queue.append(float(i))
    else:delivered=float(i)
    raw=e+delivered-env.BASAL-c
    return x1,v1,float(np.clip(raw,0,env.EMAX)),r1,float(i),float(c),float(delivered),max(raw-env.EMAX,0),max(-raw,0)

def privileged(x,v,e,r,b,p,t,regen,queue):
    a=ref.A;xx=np.full(5,x);vv=np.full(5,v);ee=np.full(5,e)
    rr=np.broadcast_to(r,(5,2)).copy();q=deque(np.full(5,z) for z in queue)
    low=ee.copy();alive=np.ones(5,bool)
    for j in range(len(queue)+20):
        u=ref.gate(ee)*a if j<20 else np.zeros(5)
        xx,vv,_,rr,i,c,_,_=env.transition(xx,vv,ee,rr,u,b,p[min(t+j+1,len(p)-1)],regen)
        if q:
            d=q.popleft();q.append(i)
        else:d=i
        raw=ee+d-env.BASAL-c
        low=np.minimum(low,raw);alive&=raw>0;ee=np.clip(raw,0,env.EMAX)
    pending=sum(q) if q else 0.
    return int(np.argmax(ee+pending+.5*low-100*(~alive)))

COLS=ref.COLS+["delivered","pending"]
def run(seed,tau,lag,arm):
    _,p,eps,_=env.exogenous(seed,ref.N)
    rng=ref.base.rng(seed,3014)
    x=(p[0,0]+rng.choice([2.,6.])+rng.uniform(-.15,.15))%8
    v=0.;e=env.ESET;r=np.ones(2);b=.075 if seed%2==0 else -.075
    regen=1-np.exp(-1/tau);q=deque([0.]*lag)
    jitter=ref.base.rng(seed,3013).random((ref.N,15))
    P=np.eye(ref.D)*4;w=np.zeros(ref.D);rows=[]
    for t in range(ref.N):
        o=ref.obs(x,v,e,r,p[t],eps[t])
        if t%20==0:
            F=ref.feat(np.broadcast_to(o,(15,4)),ref.AMP,ref.H)
            if arm=="fixed20":
                score=F@w+.12*np.sqrt(np.maximum(np.sum((F@P)*F,axis=1),0))+1e-9*jitter[t]
                k=5+int(np.argmax(score[5:10]))
            elif arm=="oracle":k=5+privileged(x,v,e,r,b,p,t,regen,q)
            else:k=5
            f=F[k];start=o[1]
        u=ref.gate(o[1])*ref.AMP[k]
        x1,v1,e1,r1,i,c,d,spill,deficit=step(x,v,e,r,u,b,p[t+1],regen,q)
        rows.append([x,v,e,*r,u,x1,v1,e1,*r1,i,c,spill,deficit,k,20,*o,d,sum(q)])
        if (t+1)%20==0 and arm=="fixed20":
            target=e1+eps[t+1,1]-start;pf=P@f;den=1+f@pf
            w+=pf*(target-f@w)/den;P-=np.outer(pf,pf)/den
        x,v,e,r=x1,v1,e1,r1
        if e<=0:break
    return np.array(rows)

def audit(tr,seed,tau,lag):
    d=dict(zip(COLS,tr.T));n=len(tr)
    assert n and np.isfinite(tr).all()
    eq=lambda x,y:np.testing.assert_allclose(x,y,atol=1e-10,rtol=1e-8)
    eq(d["next_E"]-d["E"],d["delivered"]-env.BASAL-d["motor"]-d["spill"]+d["deficit"])
    eq(d["pending"],np.cumsum(d["intake"]-d["delivered"]))
    eq(d["delivered"],np.r_[np.zeros(lag),d["intake"]][:n])
    for key in ("x","v","E","R0","R1"):eq(d["next_"+key][:-1],d[key][1:])
    eq(d["next_v"],.7*d["v"]+(.075 if seed%2==0 else -.075)*d["u"])
    eq(d["next_x"],(d["x"]+d["next_v"])%env.SIZE)
    eq(d["motor"],env.COST*d["u"]**2)
    _,p,_,_=env.exogenous(seed,ref.N)
    r=np.column_stack([d["R0"],d["R1"]])
    dx=(d["next_x"][:,None]-p[1:n+1]+env.SIZE/2)%env.SIZE-env.SIZE/2
    take=np.minimum(env.STOCK*r,env.INTAKE*r*np.exp(-.5*(dx/env.WIDTH)**2))
    eq(d["intake"],take.sum(1))
    eq(np.column_stack([d["next_R0"],d["next_R1"]]),1-(1-(r-take/env.STOCK))*np.exp(-1/tau))
    assert (d["next_E"][:-1]>0).all() and (n==ref.N or d["next_E"][-1]==0)
    return dict(steps=n,survived=int(n==ref.N and d["next_E"][-1]>0),final=float(d["next_E"][-1]),min_energy=float(d["next_E"].min()),mean_energy=float(d["E"].mean()),intake=float(d["intake"].sum()),delivered=float(d["delivered"].sum()),pending=float(d["pending"][-1]),motor=float(d["motor"].sum()),net=float(d["delivered"].sum()-env.BASAL*n-d["motor"].sum()))
