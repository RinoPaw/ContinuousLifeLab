"""9C-HIERARCHY: learned nonlinear outputs reused in second-level interfaces."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time
import nonlinear_interface_9c as ni
SEEDS=range(382,394);WORLDS=("product","square","branch");ARMS=("raw_mlp","hierarchy_mlp","mixed_mlp","raw_poly4","hierarchy_quad");CUTS=(80,200,800)
def plant(s,w,n,tag,train=False,amp=.8):
    r=ni.rng(s,1);a=r.uniform(.75,.90);rho=r.uniform(.8,.92);om=r.uniform(.18,.45);rot=rho*np.array([[np.cos(om),-np.sin(om)],[np.sin(om),np.cos(om)]])
    g=ni.rng(s,tag);u=g.uniform(-amp,amp,n);hold=np.repeat(g.uniform(-amp,amp,(n+7)//8),8)[:n];u=np.where((np.arange(n)//40)%2==0,u,hold)
    v=0.;z=np.zeros(2);c=np.empty((n,2))
    for t,q in enumerate(u):
        v=a*v+.25*q;z=rot@z+np.array([.25*q,0.]);c[t]=[v,z[0]]
    A,B=c.T;P=A*B;Q=B*B
    clean={"product":P*Q,"square":P*P+Q,"branch":np.where(Q>.06,P,-P)}[w]
    if train:clean=np.r_[A[:800],B[800:1600],P[1600:2400],Q[2400:3200],clean[3200:]]
    return u,clean+ni.rng(s,tag+1).normal(0,.04,n),np.column_stack((A,B,P,Q))
def lower(lib,mods,u):
    x=ni.sensors(lib,u);h=np.column_stack([ni.predict(m,x,"quadratic") for m in mods]);return np.column_stack((x,h))
def feature(x,arm):
    if arm=="mixed_mlp":return x
    if arm.startswith("hierarchy"):return x[:,2:]
    if arm=="raw_poly4":
        a,b=x[:,:2].T;return np.column_stack([a**i*b**(k-i) for k in range(1,5) for i in range(k+1)])
    return x[:,:2]
def kind(arm):return "linear" if arm=="raw_poly4" else "quadratic" if arm=="hierarchy_quad" else "mlp"
def run(s,w):
    u,y,truth=plant(s,w,4000,10,True);lib=[ni.calibrate(u,y,t) for t in (800,1600)];x=ni.sensors(lib,u)
    mods=[ni.fit(x[t:t+800],y[t:t+800],"quadratic",s) for t in (1600,2400)]
    packed=json.dumps([ni.pack(m) for m in lib+mods],sort_keys=True);sha=hashlib.sha256(packed.encode()).hexdigest()
    tr=lower(lib,mods,u)[3200:];tests=[plant(s,w,480,100+2*j,amp=a) for j,a in enumerate((.8,1.1))]
    tx=np.array([lower(lib,mods,t[0]) for t in tests]);ty=np.array([t[1] for t in tests]);tt=np.array([t[2] for t in tests])
    old=np.mean((tx[:,160:,2:]-tt[:,160:,2:])**2,axis=1);res={}
    for arm in ARMS:
        scores=[];preds=[];fitted=[];ab=[]
        for n in CUTS:
            m=ni.fit(feature(tr[:n],arm),y[3200:3200+n],kind(arm),s)
            p=np.array([ni.predict(m,feature(q,arm),kind(arm)) for q in tx]);preds.append(p);scores.append(np.mean((p[:,160:]-ty[:,160:])**2,axis=1));fitted.append(ni.pack(m))
            if arm.startswith("hierarchy"):
                v=[]
                for j in (2,3):
                    q=tx[0].copy();q[:,j]=tr[:n,j].mean();v.append(float(np.mean((ni.predict(m,feature(q,arm),kind(arm))[160:]-ty[0,160:])**2)))
                ab.append(v)
        after=np.array([lower(lib,mods,t[0]) for t in tests]);assert np.array_equal(after,tx) and hashlib.sha256(json.dumps([ni.pack(m) for m in lib+mods],sort_keys=True).encode()).hexdigest()==sha
        res[arm]=(dict(u=u,y=y,truth=truth,lower=np.array(packed),lower_sha=np.array(sha),models=np.array(json.dumps(fitted)),test_u=np.array([t[0] for t in tests]),test_y=ty,test_truth=tt,test_features=tx,test_pred=np.array(preds),old_mse=old,scores=np.array(scores),ablation=np.array(ab)),dict(scores=np.array(scores).tolist(),old_mse=old.tolist(),ablation=ab,params=sum(v.size for k,v in m.items() if k not in ("mu","sd")),lower_params=sum(v.size for m0 in mods for k,v in m0.items() if k not in ("mu","sd"))+sum(len(m0["B"])**2+2*len(m0["B"])+2 for m0 in lib)))
    return res
def job(s,w,out):
    rows=[]
    for arm,(a,m) in run(s,w).items():
        f=pathlib.Path(out)/f"{arm}_{w}_s{s}.npz";np.savez_compressed(f,**a);rows.append(dict(seed=s,world=w,arm=arm,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),**m))
    return rows
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",required=True,type=pathlib.Path);a=p.parse_args();a.out.mkdir(exist_ok=True);assert not list(a.out.glob("*.npz"))
    root=pathlib.Path(__file__).resolve().parents[1];start=time.time();commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip();rows=[]
    with cf.ProcessPoolExecutor(max_workers=10) as ex:
        fs={ex.submit(job,s,w,str(a.out)):(s,w) for s in SEEDS for w in WORLDS}
        for f in cf.as_completed(fs):rows+=f.result();print(len(rows),"/180",fs[f],flush=True)
    out={}
    for w in WORLDS:
        out[w]={}
        for arm in ARMS:
            q=[r for r in rows if r["world"]==w and r["arm"]==arm];assert len(q)==12
            out[w][arm]=dict(scores=np.mean([r["scores"] for r in q],axis=0).tolist(),old_mse=np.mean([r["old_mse"] for r in q],axis=0).tolist(),ablation=np.mean([r["ablation"] for r in q],axis=0).tolist() if q[0]["ablation"] else [],params=q[0]["params"],lower_params=float(np.mean([r["lower_params"] for r in q])))
    result=dict(commit=commit,seconds=time.time()-start,rows=rows,arms=out);(a.out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False));print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2),flush=True)
if __name__=="__main__":main()
