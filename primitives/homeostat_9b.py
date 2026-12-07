"""Exploratory continuous homeostatic control; no task reward."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import argparse,concurrent.futures as cf,hashlib,json,pathlib,subprocess,time
import numpy as np
import closed_loop_9a0 as base
from latent_b_9a import IV
from latent_9a import RNN
N=2000; SEEDS=range(140,146); TAUS=(0,25,75,150,300)
ARMS=("rwiv_rnn_homeostat","reactive_1step","zero","random_effort","known_physics_myopic","known_physics_horizon")
SIZE=8.; WIDTH=.55; ESET=1.5; EMAX=2.; BASAL=.006; COST=.003; STOCK=1.25; INTAKE=.05
def exogenous(s,n):
    rr=base.rng(s,1001); x=float(rr.uniform(0,SIZE));phase=float(rr.uniform(0,2*np.pi))
    t=np.arange(n+42);p=(np.array([0.,4.])[None,:]+.35*np.sin(2*np.pi*t[:,None]/700+phase))%SIZE
    eps=base.rng(s,1002).normal(size=(n+1,4))*[.006,.015,.01,.015]
    eta=base.rng(s,104).normal(size=n)*np.maximum(.05,.25*.9985**np.arange(n))
    return x,p,eps,eta
def field(x,p,R):
    dx=(np.asarray(x)[...,None]-p+SIZE/2)%SIZE-SIZE/2
    g=R*np.exp(-.5*(dx/WIDTH)**2)
    return g.sum(axis=-1),(-g*dx/WIDTH**2).sum(axis=-1)
def transition(x,v,E,R,u,b,p,regen):
    v1=.7*v+b*u;x1=(x+v1)%SIZE
    dx=(np.asarray(x1)[...,None]-p+SIZE/2)%SIZE-SIZE/2
    take=np.minimum(STOCK*R,INTAKE*R*np.exp(-.5*(dx/WIDTH)**2))
    I=take.sum(axis=-1);c=COST*u*u;raw=E+I-BASAL-c
    E1=np.clip(raw,0,EMAX);R1=1-(1-(R-take/STOCK))*(1-regen)
    return x1,v1,E1,R1,I,c,np.maximum(raw-EMAX,0),np.maximum(-raw,0)
Q=np.linspace(-1,1,33)
H=40
PLANS=np.array([np.zeros(H)]+[np.r_[np.full(k,u),np.zeros(H-k)] for k in (5,10,20,40) for u in (-1.,-.5,.5,1.)])
def oracle(x,v,E,R,b,p,t,regen,horizon):
    if not horizon:
        _,_,e,_,_,_,_,_=transition(x,v,E,R,Q,b,p[t+1],regen)
        return np.array([Q[np.argmin(.5*(e-ESET)**2+.0005*Q*Q)]])
    q=PLANS; n=len(q);xx=np.full(n,x);vv=np.full(n,v);ee=np.full(n,E);rr=np.broadcast_to(R,(n,2)).copy();loss=np.zeros(n);alive=np.ones(n,bool)
    for j in range(H):
        xx,vv,e,rr,_,_,_,_=transition(xx,vv,ee,rr,q[:,j],b,p[t+j+1],regen)
        ee=np.where(alive,e,0.);alive&=ee>0
        loss+=.5*(ee-ESET)**2+.0005*q[:,j]**2
    return q[np.argmin(loss)].copy()
def local_action(E,v,c,g,th,w,offset):
    u=0.
    for _ in range(6):
        v1=th[0]*v+th[1]*u+th[2];pred=E-BASAL-COST*u*u+w@np.array([1.,c,g*v1])+offset
        grad=(pred-ESET)*(-2*COST*u+w[2]*g*th[1])+.001*u
        u=float(np.clip(u-100*grad,-1,1))
    return u
def run(s,tau,arm,donor=None):
    x,p,eps,eta=exogenous(s,N);v=0.;E=ESET;R=np.ones(2);b=.075 if s%2==0 else -.075
    regen=1. if tau==0 else 1-np.exp(-1/tau)
    learned=arm in ("reactive_1step","rwiv_rnn_homeostat");ff=arm=="rwiv_rnn_homeostat"
    iv=IV();w=np.zeros(3);P=np.eye(3)*10;nn=RNN(s,"learned") if ff else None
    prev=None;plan=np.zeros(H);rows=[]
    for t in range(N):
        c,g=field(x,p[t],R);vo,eo,co,go=np.array([v,E,c,g])+eps[t];error=0.
        if learned:
            if prev is not None:
                ep,cp,gp,up,prior,off=prev
                target=eo-ep+BASAL+COST*up*up
                feat=np.array([1.,cp,gp*vo]);error=float(target-prior)
                if ff:nn.learn(error-off)
                w,P=base.rls(w,P,feat,target-feat@w)
            iv.receive(vo,t)
        offset=nn.advance(np.array([co,go,error,1.])) if ff else 0.
        if learned:
            q=local_action(eo,vo,co,go,iv.theta,w,offset)
        elif arm=="known_physics_myopic":
            q=float(oracle(x,v,E,R,b,p,t,regen,False)[0])
        elif arm=="known_physics_horizon":
            if t%5==0:plan=oracle(x,v,E,R,b,p,t,regen,True)
            q=float(plan[t%5])
        else:q=0.
        if arm=="zero":u=0.
        elif arm=="random_effort":u=float(donor[t%len(donor)])
        else:u=float(np.clip(q+eta[t],-1,1))
        if learned:
            iv.act(vo,u,eta[t],t)
            prior=float(w@np.array([1.,co,go*(iv.theta[0]*vo+iv.theta[1]*u+iv.theta[2])]))
            prev=(eo,co,go,u,prior,offset)
        x1,v1,e1,r1,I,cost,spill,deficit=transition(x,v,E,R,u,b,p[t+1],regen)
        rows.append([x,v,E,*R,u,q,x1,v1,e1,*r1,I,cost,spill,deficit,vo,eo,co,go,*iv.theta,*w,offset])
        x,v,E,R=x1,v1,e1,r1
        if E<=0:break
    a=np.array(rows,dtype=float)
    assert np.isfinite(a).all() and np.allclose(a[:,9]-a[:,2],a[:,12]-BASAL-a[:,13]-a[:,14]+a[:,15])
    return a
COLS="x v E R0 R1 u q next_x next_v next_E next_R0 next_R1 intake motor spill deficit obs_v obs_E obs_c obs_g a_hat b_hat c_hat w0 w1 w2 offset".split()
def metrics(a):
    d={name:a[:,i] for i,name in enumerate(COLS)}
    n=len(a);u=d["u"];E=d["E"]
    lo=E<ESET-.3;hi=E>=ESET
    return dict(steps=n,survived=bool(d["next_E"][-1]>0 and n==N),energy=float(np.mean(E)),final_energy=float(d["next_E"][-1]),intake=float(d["intake"].sum()),basal=BASAL*n,motor=float(d["motor"].sum()),spill=float(d["spill"].sum()),deficit=float(d["deficit"].sum()),rms=float(np.sqrt(np.mean(u*u))),rest=float(np.mean(abs(u)<.1)),low_effort=float(np.sqrt(np.mean(u[lo]**2))) if lo.any() else None,high_effort=float(np.sqrt(np.mean(u[hi]**2))) if hi.any() else None,b_hat=float(d["b_hat"][-1]),a_hat=float(d["a_hat"][-1]),final_stock=[float(d["next_R0"][-1]),float(d["next_R1"][-1])])
def job(s,tau,out):
    rows=[];donor=None
    for arm in ARMS:
        a=run(s,tau,arm,donor)
        if arm==ARMS[0]:donor=base.rng(s,1003).permutation(a[:,5])
        f=pathlib.Path(out)/f"{arm}_s{s}_tau{tau}.npz";np.savez_compressed(f,trace=a,columns=np.array(COLS))
        rows.append(dict(seed=s,tau=tau,arm=arm,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),**metrics(a)))
    return rows
def summarize(rows):
    out={}
    for tau in TAUS:
        out[str(tau)]={}
        for arm in ARMS:
            a=[q for q in rows if q["tau"]==tau and q["arm"]==arm];assert len(a)==len(SEEDS)
            out[str(tau)][arm]={"survived":sum(q["survived"] for q in a),**{k:float(np.mean([q[k] for q in a])) for k in ("steps","energy","final_energy","intake","motor","rms","rest")}}
    return out
def test():
    for tau in TAUS:
        x,v,e,r,I,c,sp,de=transition(0.,0.,1.5,np.ones(2),.5,.075,np.array([0.,4.]),1. if tau==0 else 1-np.exp(-1/tau))
        assert 0<=e<=EMAX and np.all((r>=0)&(r<=1)) and abs(e-1.5-I+BASAL+c+sp-de)<1e-12
    print("PASS physical energy and stock checks",flush=True)
def main():
    p=argparse.ArgumentParser();p.add_argument("--selftest",action="store_true");p.add_argument("--out",type=pathlib.Path);a=p.parse_args();test()
    if a.selftest:return
    a.out.mkdir(parents=True,exist_ok=True)
    if list(a.out.glob("*.npz")) or (a.out/"status.json").exists():raise RuntimeError("fresh directory")
    root=pathlib.Path(__file__).resolve().parents[1];start=time.time()
    files=("primitives/homeostat_9b.py","primitives/ROUND9B_PILOT.md","primitives/latent_b_9a.py","primitives/latent_9a.py","primitives/closed_loop_9a0.py")
    st=dict(commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip(),hashes={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in files},phase="running",total=180,completed=0,failed=0)
    def save():
        f=a.out/"status.tmp";f.write_text(json.dumps(st,indent=2));f.replace(a.out/"status.json")
    save();rows=[]
    with cf.ProcessPoolExecutor(max_workers=10) as ex:
        fs={ex.submit(job,s,tau,str(a.out)):(s,tau) for s in SEEDS for tau in TAUS}
        for f in cf.as_completed(fs):
            try:
                q=f.result();rows+=q;st["completed"]+=len(q);print(st["completed"],"/180",fs[f],flush=True)
            except Exception as e:st["failed"]+=1;print("FAILED",fs[f],repr(e),flush=True)
            save()
    st["seconds"]=time.time()-start;st["transitions"]=sum(q["steps"] for q in rows)
    if st["failed"]:st["phase"]="failed";save();raise SystemExit(1)
    q=summarize(rows);(a.out/"summary.json").write_text(json.dumps(dict(arms=q,rows=rows),indent=2,allow_nan=False));st["phase"]="finished";save();print(json.dumps(q,indent=2),flush=True)
if __name__=="__main__":main()
