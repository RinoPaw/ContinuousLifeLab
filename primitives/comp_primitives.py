"""Compositional transfer pilot. Observable state and operation ID;
external recursive chaining is supplied, not learned planning.
Matched 194-parameter dense and multiplicative models, affine reference.
"""
import argparse,json
from pathlib import Path
import numpy as np
H=24;B=64
def target(x,a,world):
    z=x.copy()
    m=a==0;c=.5;s=np.sqrt(.75)
    z[m]=x[m]@np.array([[c,s],[-s,c]])
    m=a==1
    if world=="affine":z[m]=x[m]*[1.25,.65]
    else:z[m,1]=x[m,1]+.65*np.sin(2.5*x[m,0])
    m=a==2;z[m]+=np.array([.35,-.45])
    return z
def held(x,a):
    q=2*(x[:,0]>=0).astype(int)+(x[:,1]>=0)
    return q==a
def make_data(r,n,train=False):
    x=r.uniform(-1,1,(n,2));a=r.integers(0,3,n)
    if train:
        bad=held(x,a)
        while bad.any():
            x[bad]=r.uniform(-1,1,(bad.sum(),2));a[bad]=r.integers(0,3,bad.sum());bad=held(x,a)
    return x,a
def init(r,mode):
    if mode=="dense":return [r.normal(0,.3,(5,H)),np.zeros(H),r.normal(0,.2,(H,2)),np.zeros(2)]
    if mode=="gate":return [r.normal(0,.3,(2,H)),np.zeros(H),r.normal(1,.1,(3,H)),r.normal(0,.2,(H,2)),np.zeros(2)]
    return [np.zeros((3,3,2))]
def pred(w,x,a,mode):
    if mode=="affine_ref":return np.einsum("bi,bij->bj",np.column_stack((x,np.ones(len(x)))),w[0][a])
    if mode=="dense":return np.tanh(np.column_stack((x,np.eye(3)[a]))@w[0]+w[1])@w[2]+w[3]
    return (np.tanh(x@w[0]+w[1])*w[2][a])@w[3]+w[4]
def grad(w,x,a,y,mode):
    d=(pred(w,x,a,mode)-y)/len(x)
    if mode=="dense":
        f=np.column_stack((x,np.eye(3)[a]));h=np.tanh(f@w[0]+w[1]);dh=d@w[2].T*(1-h*h)
        return [f.T@dh,dh.sum(0),h.T@d,d.sum(0)]
    h=np.tanh(x@w[0]+w[1]);dh=d@w[3].T;g=np.zeros_like(w[2]);np.add.at(g,a,dh*h)
    dz=dh*w[2][a]*(1-h*h)
    return [x.T@dz,dz.sum(0),g,(h*w[2][a]).T@d,d.sum(0)]
def metric(p,y):return float(np.mean((p-y)**2))
def evaluate(w,mode,world,seed):
    r=np.random.default_rng(np.random.SeedSequence([seed,303]));x,a=make_data(r,6000);y=target(x,a,world);p=pred(w,x,a,mode);m=held(x,a)
    out={"seen":metric(p[~m],y[~m]),"held":metric(p[m],y[m])}
    for length in (2,4):
        p=x.copy();y=x.copy();inside=np.ones(len(x),bool);missing=np.zeros(len(x),bool)
        prev=a.copy()
        for t in range(length):
            op=prev if t==0 else (prev+r.integers(1,3,len(x)))%3
            inside&=(abs(y)<=1).all(1);missing|=held(y,op)
            p=pred(w,p,op,mode);y=target(y,op,world);prev=op
        out[f"chain{length}"]=metric(p,y)
        out[f"chain{length}_inside"]=metric(p[inside],y[inside])
        out[f"chain{length}_held_inside"]=metric(p[inside&missing],y[inside&missing])
        out[f"chain{length}_inside_n"]=int(inside.sum())
    return out
def run(seed,mode,world,out,steps):
    r=np.random.default_rng(np.random.SeedSequence([seed,101]));w=init(r,mode)
    r=np.random.default_rng(np.random.SeedSequence([seed,202]))
    m=[np.zeros_like(v) for v in w];v=[np.zeros_like(a) for a in w]
    xs=[];ops=[];ys=[]
    for t in range(1,steps+1):
        x,a=make_data(r,B,True);y=target(x,a,world)
        if mode=="affine_ref":xs.append(x);ops.append(a);ys.append(y);continue
        g=grad(w,x,a,y,mode)
        for j in range(len(w)):
            m[j]=.9*m[j]+.1*g[j];v[j]=.999*v[j]+.001*g[j]**2
            w[j]-=.003*(m[j]/(1-.9**t))/(np.sqrt(v[j]/(1-.999**t))+1e-8)
    if mode=="affine_ref":
        x=np.concatenate(xs);a=np.concatenate(ops);y=np.concatenate(ys)
        for k in range(3):
            f=np.column_stack((x[a==k],np.ones((a==k).sum())))
            w[0][k]=np.linalg.lstsq(f,y[a==k],rcond=None)[0]
    final=evaluate(w,mode,world,seed)
    res=dict(seed=seed,mode=mode,world=world,samples=steps*B,params=sum(a.size for a in w),final=final)
    out.mkdir(parents=True,exist_ok=True);key=f"{world}_{mode}_s{seed}"
    (out/(key+".json")).write_text(json.dumps(res,indent=2));np.savez_compressed(out/(key+".npz"),*w)
    print(key,"params",res["params"],"seen/held/chain2/chain4",*[round(final[k],6) for k in ("seen","held","chain2_held_inside","chain4_held_inside")])
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--seed",type=int,default=0);p.add_argument("--steps",type=int,default=500);p.add_argument("--mode",default="dense");p.add_argument("--world",default="affine");p.add_argument("--out",default="comp_pilot");a=p.parse_args();run(a.seed,a.mode,a.world,Path(a.out),a.steps)
