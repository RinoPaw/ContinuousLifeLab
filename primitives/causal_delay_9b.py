"""Matched-energy intervention design and compact causal kernel exploration."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time
N=1120; H=81; SEEDS=range(254,270); DELAYS=(22,60); WIDTHS=(0,8)
ARMS=("white","hold","pulse_wait"); CUTS=(112,224,448,896,1120)
def rng(s,k):return np.random.default_rng(np.random.SeedSequence([s,k]))
def design(u):
    return np.lib.stride_tricks.sliding_window_view(np.r_[np.zeros(H-1),u],H)[:,::-1].copy()
def wave(s,arm,n,tag):
    r=rng(s,tag);sign=r.choice([-1.,1.],size=n)
    if arm=="white":return .24*sign
    if arm=="hold":return .24*np.repeat(sign[::14],14)[:n]
    return .24*np.sqrt(7)*np.repeat(sign[::28],28)[:n]*(np.arange(n)%28<4)
def basis():
    cols=[]
    for rate in (.22,.075):
        g=np.zeros(6);a=[]
        for t in range(H):
            g=(1-rate)*g+rate*np.r_[float(t==0),g[:-1]];a.append(g.copy())
        cols.append(np.array(a))
    q,_=np.linalg.qr(np.column_stack(cols));return q
Q=basis()
def true_kernel(delay,width):
    k=(np.arange(H)==delay).astype(float) if width==0 else np.exp(-.5*((np.arange(H)-delay)/width)**2)
    return .04*k/k.sum()
def fit(X,y,c,B):
    A=np.column_stack((c,X@B));ridge=np.r_[np.full(3,1e-6),np.full(B.shape[1],.15)]
    p=np.linalg.solve(A.T@A+np.diag(ridge),A.T@y);return B@p[3:]
def eval_kernel(k,true,Xtest,plans):
    truth=Xtest@true;pred=Xtest@k
    vals=np.array([(design(u)@true).sum()-.009*(u@u) for u in plans])
    est=np.array([(design(u)@k).sum()-.009*(u@u) for u in plans])
    return [np.linalg.norm(k-true)/np.linalg.norm(true),abs(int(k.argmax())-int(true.argmax())),k.sum(),np.mean((pred-truth)**2)/max(1e-20,np.mean(truth**2)),vals.max()-vals[est.argmax()]]
def run(s,delay,width,arm):
    k=true_kernel(delay,width);u=wave(s,arm,N,1);X=design(u)
    t=np.arange(N);phase=rng(s,2).uniform(0,2*np.pi);r=rng(s,3);e=r.normal(size=N);d=np.empty(N);a=0.
    for i in range(N):a=.85*a+.003*np.sqrt(1-.85**2)*e[i];d[i]=a
    conf=np.column_stack((np.sin(.08*t+phase),np.cos(.08*t+phase)))
    c=np.column_stack((np.ones(N),conf+rng(s,4).normal(0,.01,(N,2))))
    y=X@k-.009*u*u-.0045+.004*conf[:,0]+d+rng(s,5).normal(0,.001,N)
    corrected=y+.009*u*u+.0045
    xt=np.vstack([design(wave(s,a,560,101+j)) for j,a in enumerate(ARMS)])
    plans=np.array([np.r_[np.full(20,a),np.zeros(80)] for a in (-.8,-.4,-.2,0,.2,.4,.8)])
    scores=np.empty((2,len(CUTS),5));kernels=np.empty((2,len(CUTS),H))
    for j,B in enumerate((np.eye(H),Q)):
        for i,n in enumerate(CUTS):
            kh=fit(X[:n],corrected[:n],c[:n],B);kernels[j,i]=kh;scores[j,i]=eval_kernel(kh,k,xt,plans)
    assert np.isfinite(scores).all()
    assert np.allclose([u[:n]@u[:n] for n in CUTS],np.array(CUTS)*.24**2)
    return u,y,c,k,kernels,scores
def job(s,delay,width,out):
    rows=[]
    for arm in ARMS:
        u,y,c,k,kh,sc=run(s,delay,width,arm);f=pathlib.Path(out)/f"{arm}_s{s}_d{delay}_w{width}.npz"
        np.savez_compressed(f,u=u,y=y,c=c,true=k,kernels=kh,scores=sc,cuts=np.array(CUTS))
        rows.append(dict(seed=s,delay=delay,width=width,arm=arm,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),scores=sc.tolist()))
    return rows
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",required=True,type=pathlib.Path);a=p.parse_args();a.out.mkdir(exist_ok=True)
    assert not list(a.out.glob("*.npz"));root=pathlib.Path(__file__).resolve().parents[1];start=time.time();commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip();rows=[]
    with cf.ProcessPoolExecutor(max_workers=10) as ex:
        fs={ex.submit(job,s,d,w,str(a.out)):(s,d,w) for s in SEEDS for d in DELAYS for w in WIDTHS}
        for f in cf.as_completed(fs):
            rows+=f.result();print(len(rows),"/192",fs[f],flush=True)
    out={}
    for d in DELAYS:
        for w in WIDTHS:
            key=f"{d}/{w}";out[key]={}
            for a1 in ARMS:
                r=[r["scores"] for r in rows if r["delay"]==d and r["width"]==w and r["arm"]==a1];assert len(r)==16
                out[key][a1]=np.mean(r,axis=0).tolist()
    result=dict(commit=commit,seconds=time.time()-start,rows=rows,arms=out)
    (a.out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False));print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2),flush=True)
if __name__=="__main__":main()
