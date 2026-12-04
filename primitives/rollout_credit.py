"""Online RTRL + delayed open-loop auxiliary objective.
At current visible time only, use current observation as endpoint target for
a 4-step rollout from a past detached belief. No future values, no replay pool.
h=1 auxiliary is a gradient-magnitude/control condition. Same cadence and data.
"""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1";os.environ["OMP_NUM_THREADS"]="1"
import argparse,json,time
from collections import deque
from pathlib import Path
import numpy as np
from online_credit import N,A,P,init,data,step,direct,sensitivity,probe

def aux(w,C,start,actions,o):
    W,U=w;z=start;tape=[]
    for a in actions:
        f=np.tanh(z);g=f*(1+U[a]);z=W@g;tape.append((a,f,g))
    e=C@z-o;d=C.T@e;G=[np.zeros_like(W),np.zeros_like(U)]
    for a,f,g in reversed(tape):
        gw,gu=direct(w,f,g,a,d);G[0]+=gw;G[1]+=gu;d=(W.T@d)*(1+U[a])*(1-f*f)
    return float(.5*(e@e)),np.concatenate([x.ravel() for x in G])
def run(seed,h,steps,out,world):
    w,C=init(seed);w=[x.astype("f") for x in w];C=C.astype("f")
    a,o,m=data(seed,world,steps);z=o[0]@C;S=np.zeros((N,P),"f");mm=np.zeros(P,"f");vv=mm.copy();buf=deque(maxlen=4);num=0;extra=0;start=time.perf_counter();checks={"0":probe(w,C,world,seed)};failure=None
    for t in range(steps):
        old=z;buf.append((old.copy(),a[t]));z,p,f,g,e=step(w,C,z,a[t],o[t+1],m[t+1])
        D=sensitivity(w,old,a[t],S);grad=(C.T@e)@D;S=D-C.T@(C@D) if m[t+1] else D
        if not np.isfinite(S).all() or not np.isfinite(z).all() or not np.isfinite(grad).all():failure=t+1;break
        if m[t+1]:
            if h and len(buf)>=h:
                hist=list(buf)[-h:];_,gaux=aux(w,C,hist[0][0],[r[1] for r in hist],o[t+1]);grad+=gaux;extra+=h
            if not np.isfinite(grad).all():failure=t+1;break
            num+=1;grad/=max(1.,np.linalg.norm(grad));mm=.9*mm+.1*grad;vv=.999*vv+.001*grad*grad
            delta=.001*(mm/(1-.9**num))/(np.sqrt(vv/(1-.999**num))+1e-8);w[0]-=delta[:N*N].reshape(N,N);w[1]-=delta[N*N:].reshape(A,N)
        if t+1 in (2000,12000,24000,48000,steps):checks[str(t+1)]=probe(w,C,world,seed)
    q=dict(seed=seed,world=world,h=h,steps=steps,completed=t+1,observed=num,aux_forward_steps=extra,failure=failure,seconds=time.perf_counter()-start,checkpoints=checks)
    out.mkdir(exist_ok=True,parents=True);key=f"{world}_h{h}_s{seed}";(out/(key+".json")).write_text(json.dumps(q,indent=2));np.savez_compressed(out/(key+".npz"),W=w[0],U=w[1],C=C)
    f=checks.get(str(steps),{});print(key,"failure",failure,"roll1/4/8",*[round(f.get("roll"+str(i),-1),5) for i in (1,4,8)],"acc12",round(f.get("acc_g12",-1),4),"sec",round(q["seconds"],2),flush=True)
def selftest():
    w,C=init(0);z=np.linspace(-.3,.3,N);a=[1,2,0,1];o=np.array([.4,-.6]);l,g=aux(w,C,z,a,o)
    j=0
    for v in w:
        for ix in list(np.ndindex(v.shape))[:8]:
            old=v[ix];v[ix]=old+1e-6;up=aux(w,C,z,a,o)[0];v[ix]=old-1e-6;dn=aux(w,C,z,a,o)[0];v[ix]=old
            k=j+np.ravel_multi_index(ix,v.shape);assert abs((up-dn)/2e-6-g[k])<1e-7
        j+=v.size
    print("PASS four-step detached-anchor gradient finite differences")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--seed",type=int,default=0);p.add_argument("--world",choices=["polarity","momentum"],default="momentum");p.add_argument("--h",type=int,choices=[0,1,4],default=4);p.add_argument("--steps",type=int,default=48000);p.add_argument("--out",default="rollout_validation");p.add_argument("--selftest",action="store_true");a=p.parse_args()
    selftest() if a.selftest else run(a.seed,a.h,a.steps,Path(a.out),a.world)
