"""9B-COMMIT: exploratory physiology-gated motor dynamics."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time
import homeostat_9b as h
import closed_loop_9a0 as base
N=2000; SEEDS=range(178,198); TAUS=(75,300)
ARMS=("zero","iid","persistent","instant_gate","monostable","bistable","hopf","known_horizon")
COLS="x v E R0 R1 u next_x next_v next_E next_R0 next_R1 intake motor spill deficit m z xc yc gate obs_E".split()
def run(s,tau,arm):
    _,p,eps,_=h.exogenous(s,N)
    x=(p[0,0]+2+base.rng(s,1020).uniform(-.15,.15))%h.SIZE;v=0.;E=h.ESET;R=np.ones(2);b=.075 if s%2==0 else -.075
    r=base.rng(s,1021);noise=r.normal(size=N+1);z=noise[0];m=-.8;xc=.1;yc=0.;plan=np.zeros(h.H)
    regen=1-np.exp(-1/tau);rows=[]
    for t in range(N):
        eo=E+eps[t,1];I=3*(h.ESET-eo)/h.ESET-.25
        z=.98*z+np.sqrt(1-.98**2)*noise[t+1]
        if arm=="instant_gate":m=np.tanh(I)
        elif arm=="monostable":m+=.15*(-m+np.tanh(I))
        elif arm in ("bistable","hopf"):m+=.15*(-m+np.tanh(1.6*m+I))
        gate=1/(1+np.exp(-5*m))
        if arm=="zero":u=0.
        elif arm=="iid":u=.65*np.tanh(noise[t+1])
        elif arm=="persistent":u=.65*np.tanh(z)
        elif arm=="hopf":
            mu=.3*m;r2=xc*xc+yc*yc
            xc,yc=xc+.25*((mu-r2)*xc-.06*yc),yc+.25*((mu-r2)*yc+.06*xc)
            u=.65*np.tanh(3*xc)
        elif arm=="known_horizon":
            if t%5==0:plan=h.oracle(x,v,E,R,b,p,t,regen,True)
            u=plan[t%5]
        else:u=gate*.65*np.tanh(z)
        x1,v1,e1,r1,intake,cost,spill,deficit=h.transition(x,v,E,R,u,b,p[t+1],regen)
        rows.append([x,v,E,*R,u,x1,v1,e1,*r1,intake,cost,spill,deficit,m,z,xc,yc,gate,eo])
        x,v,E,R=x1,v1,e1,r1
        if E<=0:break
    a=np.array(rows);assert np.isfinite(a).all()
    assert np.allclose(a[:,8]-a[:,2],a[:,11]-h.BASAL-a[:,12]-a[:,13]+a[:,14])
    return a,p
def metrics(a,p):
    u=a[:,5];E=a[:,2];n=len(a);sign=np.where(abs(u)>.2,np.sign(u),0);cuts=np.r_[0,np.flatnonzero(np.diff(sign)!=0)+1,n]
    lengths=[int(j-i) for i,j in zip(cuts[:-1],cuts[1:]) if sign[i]!=0]
    active=(abs(u)>.2).astype(int)
    stable=np.convolve(active,np.ones(5,dtype=int),mode="valid")==5 if n>=5 else np.zeros(0,bool)
    starts=np.flatnonzero(np.diff(np.r_[False,stable].astype(int))==1)
    stops=np.flatnonzero(np.diff(np.r_[False,stable].astype(int))==-1)+4
    stops=stops[stops<n]
    dx=(a[:,0,None]-p[:n]+h.SIZE/2)%h.SIZE-h.SIZE/2
    last=-1;cross=0
    for d in abs(dx):
        k=int(np.argmin(d))
        if d[k]<.7:
            if last>=0 and k!=last:cross+=1
            last=k
    return dict(steps=n,survived=bool(n==N and a[-1,8]>0),energy=float(E.mean()),final=float(a[-1,8]),intake=float(a[:,11].sum()),motor=float(a[:,12].sum()),rms=float(np.sqrt(np.mean(u*u))),rest=float(np.mean(abs(u)<.1)),bout=float(np.mean(lengths)) if lengths else 0.,cross=cross,start_energy=float(E[starts].mean()) if len(starts) else None,stop_energy=float(E[stops].mean()) if len(stops) else None)
def job(s,tau,out):
    rows=[]
    for arm in ARMS:
        a,p=run(s,tau,arm);f=pathlib.Path(out)/f"{arm}_s{s}_tau{tau}.npz"
        np.savez_compressed(f,trace=a,columns=np.array(COLS),centers=p[:len(a)+1])
        rows.append(dict(seed=s,tau=tau,arm=arm,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),**metrics(a,p)))
    return rows
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",required=True,type=pathlib.Path);a=p.parse_args()
    a.out.mkdir(exist_ok=True);assert not list(a.out.glob("*.npz"));root=pathlib.Path(__file__).resolve().parents[1];start=time.time()
    commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip();rows=[]
    with cf.ProcessPoolExecutor(max_workers=10) as ex:
        fs={ex.submit(job,s,tau,str(a.out)):(s,tau) for s in SEEDS for tau in TAUS}
        for f in cf.as_completed(fs):
            rows+=f.result();print(len(rows),"/320",fs[f],flush=True)
    out={}
    for tau in TAUS:
        out[str(tau)]={}
        for arm in ARMS:
            q=[r for r in rows if r["tau"]==tau and r["arm"]==arm];assert len(q)==20
            d={k:float(np.mean([r[k] for r in q])) for k in ("steps","energy","final","intake","motor","rms","rest","bout","cross")}
            d["survived"]=sum(r["survived"] for r in q)
            g=[r["stop_energy"]-r["start_energy"] for r in q if r["start_energy"] is not None and r["stop_energy"] is not None]
            d["gap"]=float(np.mean(g)) if g else None;d["gap_n"]=len(g);out[str(tau)][arm]=d
    result=dict(commit=commit,seconds=time.time()-start,transitions=sum(q["steps"] for q in rows),arms=out,rows=rows)
    (a.out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False))
    print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2),flush=True)
if __name__=="__main__":main()
