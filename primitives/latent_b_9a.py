"""9A-LATENT-B: independent structural IV and residual predictor."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import argparse, concurrent.futures as cf, hashlib, json, pathlib, subprocess, time
import numpy as np
import closed_loop_9a0 as base
from latent_9a import RNN
import wiv_9a
N=8000; E=1000; RHO=.90; SEEDS=range(120,140)
ARMS=("rwiv_rnn_feedforward","rwiv_reactive","9a0_rls_reactive","zero","random_effort")
class IV:
    def __init__(self):
        self.zz=np.zeros((8,8));self.zx=np.zeros((8,3));self.zy=np.zeros(8)
        self.xx=np.zeros((3,3));self.xy=np.zeros(3);self.yy=0.;self.n=0
        self.ring=np.zeros(8);self.prev=None;self.pending=None
        self.theta=np.zeros(3);self.var=0.;self.cond=0.;self.valid=False;self.fail=0
    def receive(self,y,t):
        if self.pending is not None:
            z,x,o=self.pending;v=y-RHO*o
            self.zz+=np.outer(z,z);self.zx+=np.outer(z,x);self.zy+=z*v
            self.xx+=np.outer(x,x);self.xy+=x*v;self.yy+=v*v;self.n+=1
        if t>=200 and t%20==0:
            try:
                C=np.linalg.cholesky(self.zz);A=np.linalg.solve(C,self.zx);v=np.linalg.solve(C,self.zy)
                th,_,rank,s=np.linalg.lstsq(A,v,rcond=None)
                if rank!=3 or not np.isfinite(th).all():raise np.linalg.LinAlgError("rank")
                noise=max(0.,float(self.yy-2*th@self.xy+th@self.xx@th))/max(1,self.n-3)
                _,sing,V=np.linalg.svd(A,full_matrices=False)
                var=noise*float(np.sum((V[:,1]/sing)**2))
                if not np.isfinite(var):raise np.linalg.LinAlgError("variance")
                self.theta=th;self.var=var;self.cond=float(s[0]/s[-1]);self.valid=True
            except np.linalg.LinAlgError:self.fail+=1
    def act(self,o,u,eta,t):
        self.ring[1:]=self.ring[:-1];self.ring[0]=eta
        x=np.array([o,u,1.])
        self.pending=(np.r_[self.ring[:7],1.],x-RHO*self.prev,o) if t>=7 else None
        self.prev=x
def gradient(th,k,f,offset,var):
    q=np.tanh(k@f);p=th[0]*f[0]+th[1]*q+offset
    return (th[1]*p+(.05+var)*q)*(1-q*q)*f
def run(s,arm,phase,state=None,donor=None):
    train=phase=="train";n=N if train else E
    d,eps,eta=base.streams(s,phase,n);b=base.gain(s)
    rw=arm.startswith("rwiv");ff=arm=="rwiv_rnn_feedforward";rls=arm=="9a0_rls_reactive"
    iv=IV();th=np.zeros(3);P=np.eye(3)*10;k=np.zeros(3 if ff else 2);nn=RNN(s,"learned") if ff else None
    if state is not None:
        th,k,iv.var=state[:3];th=th.copy();k=k.copy();iv.theta=th.copy()
        if ff:nn.W,nn.V,nn.w=[a.copy() for a in state[3]]
    x=0.;prev=None;offprev=0.;ring=np.zeros((200,3));G=np.zeros((3,3))
    z={a:np.zeros(n) for a in ("x","x_next","o","u","eta","prediction","offset","raw_residual","gram_min","var_b","condition","loss","saturated")}
    z.update(theta=np.zeros((n,3)),k=np.zeros((n,len(k))),disturbance=d.T,obs_noise=eps[:-1],terminal_obs_noise=np.array(eps[-1]))
    for t in range(n):
        o=x+eps[t];r=0.
        if prev is not None:
            oldo,oldu,oldtheta=prev;r=o-oldtheta[0]*oldo-oldtheta[1]*oldu
            if ff and train:nn.learn(float(r-offprev))
            if train and rls:
                p=np.array([oldo,oldu,1.]);th,P=base.rls(th,P,p,o-p@th)
        if train and rw:iv.receive(o,t);th=iv.theta.copy()
        offset=nn.advance(np.array([r,0.,0.,1.])) if ff else th[2]
        f=np.array([o,1.,offset] if ff else [o,1.])
        if train and (rls or (rw and iv.valid)):
            var=iv.var if rw else 0.
            k-=.02*gradient(th,k,f,offset,var)/(1+var*float(f@f))
        if arm=="zero":u=0.
        elif arm=="random_effort":u=float(donor[t])
        else:u=float(np.clip(np.tanh(k@f)+eta[t],-1,1))
        if train and rw:iv.act(o,u,eta[t],t)
        pred=th[0]*o+th[1]*u+offset
        prev=(o,u,th.copy());offprev=offset
        nxt=.92*x+b*u+d[:,t].sum()
        p=np.array([o,u,1.]);j=t%200;G+=np.outer(p,p)-np.outer(ring[j],ring[j]);ring[j]=p
        vals=(x,nxt,o,u,eta[t],pred,offset,r,np.linalg.eigvalsh((G+G.T)/2/min(t+1,200))[0],iv.var,iv.cond,.5*(nxt*nxt+.05*u*u),float(abs(u)==1))
        for key,v in zip(("x","x_next","o","u","eta","prediction","offset","raw_residual","gram_min","var_b","condition","loss","saturated"),vals):z[key][t]=v
        z["theta"][t]=th;z["k"][t]=k
        if not np.isfinite(nxt) or not np.isfinite(k).all() or not np.isfinite(th).all():raise FloatingPointError((s,arm,phase,t))
        x=nxt
    if train and rw:
        iv.receive(x+eps[-1],n);th=iv.theta.copy()
        ref=wiv_9a.fit(np.r_[z["o"],x+eps[-1]],z["u"],z["eta"],RHO,False)[0]
        assert np.allclose(th,ref,atol=1e-8,rtol=1e-7)
    return z,(th.copy(),k.copy(),iv.var,[nn.W.copy(),nn.V.copy(),nn.w.copy()] if ff else None),iv.fail
def metrics(z):
    y=np.r_[z["o"][1:],z["x_next"][-1]+z["terminal_obs_noise"]]
    return dict(mse=float(np.mean(z["x_next"]**2)),loss=float(np.mean(z["loss"])),effort=float(np.sqrt(np.mean(z["u"]**2))),saturation=float(np.mean(z["saturated"])),pred_mse=float(np.mean((y-z["prediction"])**2)),gram=float(np.mean(z["gram_min"][1000:]>=.001)) if len(y)>1000 else None)
def job(s,out):
    rows=[];donors=None
    for arm in ARMS:
        tr,st,fail=run(s,arm,"train",donor=base.rng(s,901).permutation(donors[0]) if arm=="random_effort" else None)
        ev,_,_=run(s,arm,"eval",st,base.rng(s,902).permutation(donors[1]) if arm=="random_effort" else None)
        if arm==ARMS[0]:donors=(tr["u"].copy(),ev["u"].copy())
        if arm=="random_effort":
            assert np.array_equal(np.sort(tr["u"]),np.sort(donors[0])) and np.array_equal(np.sort(ev["u"]),np.sort(donors[1]))
        assert np.all(ev["theta"]==ev["theta"][0]) and np.all(ev["k"]==ev["k"][0])
        f=pathlib.Path(out)/f"{arm}_s{s}.npz"
        np.savez_compressed(f,**{p+"_"+k:v for p,z in (("train",tr),("eval",ev)) for k,v in z.items()},terminal_theta=st[0])
        rows.append(dict(seed=s,arm=arm,theta=st[0].tolist(),rank_failures=fail,train=metrics(tr),eval=metrics(ev),sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
    return rows
def summarize(rows):
    out={}
    for a in ARMS:
        qs=sorted([q for q in rows if q["arm"]==a],key=lambda q:q["seed"]);assert len(qs)==20
        b=np.array([base.gain(q["seed"]) for q in qs]);th=np.array([q["theta"] for q in qs])
        sign=np.sign(th[:,1])==np.sign(b)
        v=dict(sign=int(sign.sum()),joint=int(np.sum((np.abs(th[:,0]-.92)<=.1)&(np.abs(th[:,1]-b)/.4<=.15)&sign)),a_mae=float(np.mean(abs(th[:,0]-.92))),b_mre=float(np.mean(abs(th[:,1]-b)/.4)),rank_failures=sum(q["rank_failures"] for q in qs),gram=float(np.mean([q["train"]["gram"] for q in qs])))
        for m in ("mse","loss","effort","saturation","pred_mse"):v[m]=float(np.mean([q["eval"][m] for q in qs]))
        v["max_saturation"]=max(q["eval"]["saturation"] for q in qs);out[a]=v
    ff=out[ARMS[0]];react=out[ARMS[1]];rls=out[ARMS[2]]
    per={(q["seed"],q["arm"]):q["eval"]["mse"] for q in rows}
    wins=sum(per[s,ARMS[0]]<per[s,ARMS[1]] for s in SEEDS)
    targets=dict(joint=ff["joint"]>=18,sign=ff["sign"]==20,reactive=ff["mse"]<=.9*react["mse"],rls=ff["mse"]<=.9*rls["mse"],wins=wins>=16,saturation=ff["max_saturation"]<=.1)
    return dict(arms=out,targets=targets,paired_wins=wins,rows=rows)
def test():
    r=np.random.default_rng(999);th=r.normal(size=3);k=r.normal(size=3);f=r.normal(size=3);off=.2;var=.1
    def loss(k):
        q=np.tanh(k@f);p=th[0]*f[0]+th[1]*q+off;return .5*(p*p+(.05+var)*q*q)
    g=gradient(th,k,f,off,var)
    for j in range(3):
        v=np.eye(3)[j]*1e-6;assert abs(g[j]-(loss(k+v)-loss(k-v))/2e-6)<1e-7
    u=r.normal(size=240);o=np.zeros(241)
    for t in range(240):o[t+1]=.92*o[t]-.4*u[t]+.1
    iv=IV()
    for t in range(241):
        iv.receive(o[t],t)
        if t<240:iv.act(o[t],u[t],u[t],t)
    assert np.allclose(iv.theta,[.92,-.4,.1],atol=1e-8)
    print("PASS actor gradient and noiseless IV",flush=True)
def main():
    p=argparse.ArgumentParser();p.add_argument("--selftest",action="store_true");p.add_argument("--out",type=pathlib.Path);a=p.parse_args();test()
    if a.selftest:return
    a.out.mkdir(parents=True,exist_ok=True)
    if list(a.out.glob("*.npz")) or (a.out/"status.json").exists():raise RuntimeError("fresh directory")
    root=pathlib.Path(__file__).resolve().parents[1];start=time.time()
    files=("primitives/latent_b_9a.py","primitives/ROUND9A_LATENT_B.md","primitives/latent_9a.py","primitives/closed_loop_9a0.py","primitives/wiv_9a.py")
    st=dict(commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip(),hashes={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in files},phase="running",total=100,completed=0,failed=0)
    def save():
        f=a.out/"status.tmp";f.write_text(json.dumps(st,indent=2));f.replace(a.out/"status.json")
    save();rows=[]
    with cf.ProcessPoolExecutor(max_workers=10) as ex:
        fs={ex.submit(job,s,str(a.out)):s for s in SEEDS}
        for f in cf.as_completed(fs):
            try:
                q=f.result();rows+=q;st["completed"]+=len(q);print(st["completed"],"/100 seed",fs[f],flush=True)
            except Exception as e:st["failed"]+=1;print("FAILED",fs[f],repr(e),flush=True)
            save()
    st["seconds"]=time.time()-start
    if st["failed"]:st["phase"]="failed";save();raise SystemExit(1)
    q=summarize(rows);(a.out/"summary.json").write_text(json.dumps(q,indent=2,allow_nan=False));st["phase"]="finished";save();print(json.dumps({k:v for k,v in q.items() if k!="rows"},indent=2),flush=True)
if __name__=="__main__":main()
