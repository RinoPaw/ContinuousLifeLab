"""9C latent routing without supplied phase labels."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time,itertools
import state_realization_9c as era
import nonlinear_interface_9c as ni
SEEDS=range(394,406);WORLDS=("product","square","branch");ARMS=("linear","flat","hierarchy");T=5600;PH=800;FIRST=400;STEP=100
def plant(s,w,n,tag,phase=None):
    r=ni.rng(s,1);a=r.uniform(.75,.90);rho=r.uniform(.8,.92);om=r.uniform(.18,.45);rot=rho*np.array([[np.cos(om),-np.sin(om)],[np.sin(om),np.cos(om)]])
    g=ni.rng(s,tag);u=g.uniform(-.8,.8,n);hold=np.repeat(g.uniform(-.8,.8,(n+7)//8),8)[:n];u=np.where((np.arange(n)//40)%2==0,u,hold)
    v=0.;z=np.zeros(2);c=np.empty((n,2))
    for t,q in enumerate(u):
        v=a*v+.25*q;z=rot@z+np.array([.25*q,0.]);c[t]=[v,z[0]]
    A,B=c.T;P=A*B;Q=B*B;H={"product":P*Q,"square":P*P+Q,"branch":np.where(Q>.06,P,-P)}[w]
    vals=np.array([A,B,P,Q,H,P,H]);idx=np.full(n,phase,int) if phase is not None else np.arange(n)//PH
    return u,vals[idx,np.arange(n)]+ni.rng(s,tag+1).normal(0,.04,n),vals
def ident(m):return hashlib.sha256(json.dumps(m,sort_keys=True).encode()).hexdigest()[:20]
def unpack(m):return {k:np.array(v) if isinstance(v,list) else v for k,v in m.items()}
def feat(x):
    return np.column_stack([x]+[(x[:,i]*x[:,j])[:,None] for i in range(x.shape[1]) for j in range(i,x.shape[1])])
def closure(k,bank):
    if not k:return set()
    return {k}.union(*(closure(j,bank) for j in bank[k].get("parents",[])))
def complexity(k,bank):
    return sum(bank[j]["coeff"] for j in closure(k,bank))
def ev(k,bank,u,cache):
    if k is None:return np.zeros(len(u))
    if k in cache:return cache[k]
    m=bank[k]
    if m["kind"]=="era":p=era.predict(unpack(m["model"]),u)
    else:
        x=feat(np.column_stack([ev(j,bank,u,cache) for j in m["parents"]]));q=(x-np.array(m["mu"]))/np.array(m["sd"]);p=m["w"][0]+q@np.array(m["w"][1:])
    cache[k]=p;return p
def audit(u,y,active,archive,bank,arm):
    mid=len(u)-100;lo=mid-300;cache={};temp=dict(bank);opts=[None,active]+archive
    def add(m):
        k=ident(m);temp[k]=m;opts.append(k);return k
    X=era.design(u);b,h=era.fir_fit(X[lo:mid],y[lo:mid]);ms,_=era.realization(h,b)
    for r,m in ms.items():
        if r in (1,2,3,4,6,8):add(dict(kind="era",model=ni.pack(m),depth=0,coeff=era.count(r)))
    if arm!="linear":
        parents=[j for j in archive if temp[j]["depth"]<3 and (arm=="hierarchy" or temp[j]["kind"]=="era")]
        for ids in itertools.chain(((j,) for j in parents),itertools.combinations(parents,2)):
            x=feat(np.column_stack([ev(j,temp,u,cache) for j in ids]));tr=x[lo:mid];mu=tr.mean(0);sd=np.maximum(tr.std(0),.01);q=(x-mu)/sd;f=np.column_stack((np.ones(len(q)),q));a=f[lo:mid];reg=.02*np.eye(a.shape[1]);reg[0,0]=1e-8;w=np.linalg.solve(a.T@a+reg,a.T@y[lo:mid])
            k=add(dict(kind="quad",parents=list(ids),mu=mu.tolist(),sd=sd.tolist(),w=w.tolist(),depth=1+max(temp[j]["depth"] for j in ids),coeff=int(len(w)+2*len(mu))))
            cache[k]=f@w
    opts=list(dict.fromkeys(opts));scores=[50*np.log(np.mean((ev(k,temp,u,cache)[mid:]-y[mid:])**2)+1e-10)+.5*complexity(k,temp)*np.log(100) for k in opts]
    k=opts[int(np.argmin(scores))];bank.update({j:temp[j] for j in closure(k,temp)})
    if k is not None and k not in archive and all(np.mean((ev(k,temp,u,cache)[mid:]-ev(j,temp,u,cache)[mid:])**2)>.002 for j in archive):
        archive.append(k)
        if len(archive)>12:archive.pop(0)
    return k,float(min(scores)),len(opts)
def run(s,w,arm):
    u,y,truth=plant(s,w,T,10);bank={};archive=[];active=None;logs=[];p=np.zeros(T);depth=np.zeros(T,int);coeff=np.zeros(T,int);probes=[];py=[];pp=[];pu=[]
    for t in range(FIRST,T+1,STEP):
        start=max(0,t-560);old=active;oldarchive=set(archive);active,score,n=audit(u[start:t],y[start:t],active,archive,bank,arm);d=bank[active]["depth"] if active else -1
        logs.append(dict(t=t,root=active,depth=d,coeff=complexity(active,bank),archive=archive.copy(),score=score,nopts=n,recall=active!=old and active in oldarchive))
        if t%PH==0:
            ph=t//PH-1;tu,ty,_=plant(s,w,480,100+2*ph,ph);pr=ev(active,bank,tu,{})
            probes.append(dict(phase=ph,root=active,depth=d,mse=float(np.mean((pr[160:]-ty[160:])**2))));pu.append(tu);py.append(ty);pp.append(pr)
        if t==T:break
        stop=min(t+STEP,T);p[t:stop]=ev(active,bank,u[start:stop],{})[t-start:];depth[t:stop]=d;coeff[t:stop]=complexity(active,bank)
    m=dict(online=float(np.mean((p[FIRST:]-y[FIRST:])**2)),mean_coeff=float(coeff[FIRST:].mean()),max_depth=int(depth[FIRST:].max()),deep_fraction=float(np.mean(depth[FIRST:]>=2)),archive=len(archive),bank=len(bank),recalls=sum(q["recall"] for q in logs))
    for ph in range(7):
        lo=max(FIRST,ph*PH);hi=(ph+1)*PH;m[f"phase{ph}"]=float(np.mean((p[lo:hi]-y[lo:hi])**2));m[f"probe{ph}"]=probes[ph]["mse"];m[f"depth{ph}"]=probes[ph]["depth"]
        if ph:m[f"early{ph}"]=float(np.mean((p[lo:lo+300]-y[lo:lo+300])**2))
    return dict(u=u,y=y,truth=truth,pred=p,depth=depth,coeff=coeff,logs=np.array(json.dumps(logs)),bank=np.array(json.dumps(bank)),probes=np.array(json.dumps(probes)),probe_u=np.array(pu),probe_y=np.array(py),probe_pred=np.array(pp)),m
def job(s,w,out):
    rows=[]
    for arm in ARMS:
        a,m=run(s,w,arm);f=pathlib.Path(out)/f"{arm}_{w}_s{s}.npz";np.savez_compressed(f,**a);rows.append(dict(seed=s,world=w,arm=arm,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),**m))
    return rows
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",required=True,type=pathlib.Path);a=p.parse_args();a.out.mkdir(exist_ok=True);assert not list(a.out.glob("*.npz"))
    root=pathlib.Path(__file__).resolve().parents[1];start=time.time();commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip();rows=[]
    with cf.ProcessPoolExecutor(max_workers=10) as ex:
        fs={ex.submit(job,s,w,str(a.out)):(s,w) for s in SEEDS for w in WORLDS}
        for f in cf.as_completed(fs):rows+=f.result();print(len(rows),"/108",fs[f],flush=True)
    out={}
    for w in WORLDS:
        out[w]={}
        for arm in ARMS:
            q=[r for r in rows if r["world"]==w and r["arm"]==arm];assert len(q)==12
            out[w][arm]={k:float(np.mean([r[k] for r in q])) for k in q[0] if k not in ("seed","world","arm","sha256")}
    result=dict(commit=commit,seconds=time.time()-start,rows=rows,arms=out);(a.out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False));print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2),flush=True)
if __name__=="__main__":main()
