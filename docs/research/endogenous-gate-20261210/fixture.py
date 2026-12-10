import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
K=.1

def eq(H):
    def state(r):
        p=(1-r)/(1+2*r+2*r*r)
        return np.array([2*r*p,p,2*r*r*p])
    r=brentq(lambda r:4*r*r-1-H*state(r)[2]/(K+state(r)[2]),.5,1)
    return state(r)

def rhs(t,z,H,g=None,block=False):
    x,p,q=z
    r=1-x-p-q
    h=H*(q/(K+q) if g is None else g)
    return np.array([2*p*r-x,2*x*r-(1+h)*p,(0 if block else x*r)-q])

def run(z,H,g=None,block=False):
    s=solve_ivp(lambda t,z:rhs(t,z,H,g,block),(0,300),z,rtol=1e-10,atol=1e-12,dense_output=True)
    assert s.success
    assert np.min(s.y)>-1e-8 and np.max(s.y.sum(axis=0))<1+1e-8
    return s

if __name__=='__main__':
    z0=eq(2);g0=z0[2]/(K+z0[2]);print('baseline',z0,'g0',g0,'h0',2*g0,'fixed threshold',3/g0)
    for H in [2,4,8,12,20,100]:
        z=eq(H);s=run(z0,H);f=run(z0,H,g0)
        h=H*z[2]/(K+z[2]);print('H',H,'eq',z,'h',h,'j',h*z[1],'live',s.y[:,-1],'frozen',f.y[:,-1]); assert np.max(np.abs(s.y[:,-1]-z))<1e-7
    for block in [False,True]:
        s=run(z0,12,block=block);print('blocked',block,'state',s.y[:,-1]);
    for t in [0,1,2,5,10,20,50,100,300]:
        print('time',t,'live',run(z0,12).sol(t),'frozen',run(z0,12,g0).sol(t))

# Finite-population CTMC realization of the toy rate equations; not a thermodynamic calibration.
def ctmc(N,H,gate,z0,seed,T=100):
    import random, math
    rng=random.Random(seed)
    x,p,q=map(int,np.rint(N*z0)); t=0.
    while t<T and x+p>0:
        r=1-(x+p+q)/N
        h=H*(q/(.1*N+q) if gate is None else gate)
        a=2*p*r; b=x; c=2*x*r; d=(1+h)*p; e=x*r; f=q
        total=a+b+c+d+e+f
        if not total: break
        t+=rng.expovariate(total)
        if t>T:break
        u=rng.random()*total
        if u<a:x+=1
        elif u<a+b:x-=1
        elif u<a+b+c:p+=1
        elif u<a+b+c+d:p-=1
        elif u<a+b+c+d+e:q+=1
        else:q-=1
        assert min(x,p,q)>=0 and x+p+q<=N
    return x+p==0, min(t,T)

if __name__=='__main__':
    import csv
    z0=eq(2); g0=z0[2]/(.1+z0[2]); rows=[]
    for N in [100,500,2000]:
        for label,g in [('live',None),('frozen',g0)]:
            results=[ctmc(N,12,g,z0,100000*N+i) for i in range(100)]
            rows += [(N,label,i,int(e),t) for i,(e,t) in enumerate(results)]
            print('CTMC',N,label,'extinct',sum(e for e,t in results),'mean restricted time',np.mean([t for e,t in results]))
    with open('ctmc_results.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['capacity','gate','seed_index','extinct','time_or_censor']);w.writerows(rows)
