"""Continuous latent motor persistence learned by conditional Gaussian score."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time
import homeostat_9b as h
import closed_loop_9a0 as base
N=2000; SEEDS=range(210,230); TAUS=(75,300)
ARMS=("iid_frozen","persistent_frozen","rho_learn","dir_learn","joint_learn")
G=.995;L=.99;INIT=np.log(.48/.015)
COLS="x v E R0 R1 u next_x next_v next_E next_R0 next_R1 intake motor spill deficit rho z d gate td w_rho_norm w_dir_norm".split()
def sig(x):return 1/(1+np.exp(-np.clip(x,-30,30)))
def feat(v,E,c,g,z):
    return np.array([1.,np.clip((h.ESET-E)/h.ESET,-1,1),np.clip(c,0,2),np.clip(g,-2,2),np.clip(4*v,-1,1),np.tanh(z)])
def drive(E):return max(0.,(h.ESET-E)/h.ESET)**2
def cap(e):
    return e*min(1.,50/max(1e-12,float(np.linalg.norm(e))))
def params(f,wr,wd,iid=False):
    q=sig(wr@f);rho=0. if iid else .5+.495*q;d=.5*np.tanh(wd@f)
    return rho,d,q
def run(s,tau,arm):
    _,p,eps,_=h.exogenous(s,N)
    x=(p[0,0]+2+base.rng(s,1020).uniform(-.15,.15))%h.SIZE;v=0.;E=h.ESET;R=np.ones(2);b=.075 if s%2==0 else -.075
    noise=base.rng(s,1021).normal(size=N+1);z=noise[0]
    wr=np.array([INIT,0.,0.,0.,0.,0.]);wd=np.zeros(6);wc=np.zeros(6);er=np.zeros(6);ed=np.zeros(6);ec=np.zeros(6)
    lr=arm in ("rho_learn","joint_learn");ld=arm in ("dir_learn","joint_learn");learn=lr or ld
    regen=1-np.exp(-1/tau);rows=[]
    for t in range(N):
        c,g=h.field(x,p[t],R);vo,eo,co,go=np.array([v,E,c,g])+eps[t];f=feat(vo,eo,co,go,z)
        rho,d,q=params(f,wr,wd,arm=="iid_frozen");sd=np.sqrt(1-rho*rho);xi=noise[t+1]
        z1=rho*z+(1-rho)*d+sd*xi;gate=sig(5*np.tanh(3*(h.ESET-eo)/h.ESET-.25));u=.65*gate*np.tanh(z1)
        x1,v1,e1,r1,intake,cost,spill,deficit=h.transition(x,v,E,R,u,b,p[t+1],regen)
        c1,g1=h.field(x1,p[t+1],r1);vp,ep,cp,gp=np.array([v1,e1,c1,g1])+eps[t+1];f1=feat(vp,ep,cp,gp,z1)
        td=drive(eo)-drive(ep)+(G*float(wc@f1) if e1>0 else 0.)-float(wc@f)
        if learn:
            ec=cap(G*L*ec+f)
            sr=(xi*(z-d)/sd-rho*(xi*xi-1)/(sd*sd))*.495*q*(1-q)*f
            ss=xi*(1-rho)/sd*.5*(1-np.tanh(wd@f)**2)*f
            er=cap(G*L*er+sr);ed=cap(G*L*ed+ss)
            wc+=.03*td*ec/max(1.,float(np.linalg.norm(ec)))
            if lr:wr=np.clip(wr+.04*td*er,-8,8)
            if ld:wd=np.clip(wd+.04*td*ed,-8,8)
        rows.append([x,v,E,*R,u,x1,v1,e1,*r1,intake,cost,spill,deficit,rho,z1,d,gate,td,np.linalg.norm(wr-np.array([INIT,0,0,0,0,0])),np.linalg.norm(wd)])
        x,v,E,R,z=x1,v1,e1,r1,z1
        if E<=0:break
    a=np.array(rows);assert np.isfinite(a).all() and np.allclose(a[:,8]-a[:,2],a[:,11]-h.BASAL-a[:,12]-a[:,13]+a[:,14])
    return a,wr,wd,wc
def metrics(a):
    n=len(a);u=a[:,5];sign=np.where(abs(u)>.2,np.sign(u),0);cuts=np.r_[0,np.flatnonzero(np.diff(sign)!=0)+1,n]
    lengths=[j-i for i,j in zip(cuts[:-1],cuts[1:]) if sign[i]!=0]
    return dict(steps=n,survived=bool(n==N and a[-1,8]>0),energy=float(a[:,2].mean()),final=float(a[-1,8]),intake=float(a[:,11].sum()),motor=float(a[:,12].sum()),rms=float(np.sqrt(np.mean(u*u))),bout=float(np.mean(lengths)) if lengths else 0.,rho=float(a[:,15].mean()),rho_early=float(a[:min(300,n),15].mean()),rho_late=float(a[-min(300,n):,15].mean()),rho_sd=float(a[:,15].std()),dir_abs=float(abs(a[:,17]).mean()),rho_change=float(a[-1,20]),dir_change=float(a[-1,21]))
def job(s,tau,out):
    rows=[]
    for arm in ARMS:
        a,wr,wd,wc=run(s,tau,arm);f=pathlib.Path(out)/f"{arm}_s{s}_tau{tau}.npz"
        np.savez_compressed(f,trace=a,columns=np.array(COLS),w_rho=wr,w_dir=wd,w_critic=wc)
        rows.append(dict(seed=s,tau=tau,arm=arm,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),**metrics(a)))
    return rows
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",required=True,type=pathlib.Path);a=p.parse_args()
    a.out.mkdir(exist_ok=True);assert not list(a.out.glob("*.npz"));root=pathlib.Path(__file__).resolve().parents[1];start=time.time()
    commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip();rows=[]
    with cf.ProcessPoolExecutor(max_workers=10) as ex:
        fs={ex.submit(job,s,tau,str(a.out)):(s,tau) for s in SEEDS for tau in TAUS}
        for f in cf.as_completed(fs):
            rows+=f.result();print(len(rows),"/200",fs[f],flush=True)
    out={}
    for tau in TAUS:
        out[str(tau)]={}
        for arm in ARMS:
            q=[r for r in rows if r["tau"]==tau and r["arm"]==arm];assert len(q)==20
            d={k:float(np.mean([r[k] for r in q])) for k in ("steps","energy","final","intake","motor","rms","bout","rho","rho_early","rho_late","rho_sd","dir_abs","rho_change","dir_change")}
            d["survived"]=sum(r["survived"] for r in q);out[str(tau)][arm]=d
    result=dict(commit=commit,seconds=time.time()-start,transitions=sum(q["steps"] for q in rows),arms=out,rows=rows)
    (a.out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False))
    print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2),flush=True)
if __name__=="__main__":main()
