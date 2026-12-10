"""Analytical observer fixture; no native Yuan chemistry or formal seed use."""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import minimize_scalar

def equilibrium(h):
    t = np.sqrt(1+h)
    p = max(0., (1-t/2)/(1+t))
    return np.array([t*p,p])

def rhs(t,z,h):
    x,p=z
    r=1-x-p
    return [2*p*r-x, 2*x*r-(1+h)*p]

if __name__ == "__main__":
    print("h, x_eq, p_eq, flux_eq, x_numeric, p_numeric")
    for h in [0,.5,1.25,2,2.9,3,3.5]:
        target=equilibrium(h)
        z=solve_ivp(rhs,[0,2000],[.15,.15],args=(h,),rtol=1e-10,atol=1e-12).y[:,-1]
        print(h,*target,h*target[1],*z)
        # Critical point has slow non-exponential decay; not a finite-time zero.
        assert np.max(np.abs(z-target)) < (3e-4 if h==3 else 1e-7)
    opt=minimize_scalar(lambda h:-h*equilibrium(h)[1],bounds=(0,3),method="bounded")
    assert abs(opt.x-1.25)<1e-5 and abs(opt.fun+.125)<1e-10
    print("maximum",opt.x,-opt.fun)
