"""D10: computational development paid by action-contingent resources."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time,itertools
import latent_routing_9c as lr
import nonlinear_interface_9c as ni
import state_realization_9c as era
T=5600;PH=800;FIRST=400;STEP=100;SEEDS=range(406,418)
WORLDS=("product","square","branch");SUP=(.016,.019)
ARMS=("zero","mse","resource_flat","resource_hierarchy","oracle")
COLS="alive energy pred choice correct intake basal active_cost storage_cost audit_cost build_cost spill ledger_error depth active_coeff archive_coeff".split()
def plant(s,w):
    u,_,vals=lr.plant(s,w,T,10);A,B=vals[:2];P=3*A*B;Q=3*B*B-.12
    H={"product":8*A*B**3-.06,"square":4*(A*B)**2+2*B*B-.12,"branch":3*A*B*np.where(B*B>.06,1,-1)}[w]
    targets=np.array([A,B,P,Q,H,P,H]);y=targets[np.arange(T)//PH,np.arange(T)]+ni.rng(s,11).normal(0,.04,T);c=ni.rng(s,15).uniform(-.18,.18,T)
    return u,y,c
def audit(u,y,c,active,archive,bank,arm,high):
    mid=len(u)-100;lo=mid-300;cache={};temp=dict(bank);opts=[None,active]+archive
    def add(m):
        k=lr.ident(m);temp[k]=m;opts.append(k);return k
    X=era.design(u);b,h=era.fir_fit(X[lo:mid],y[lo:mid]);ms,_=era.realization(h,b)
    for r,m in ms.items():
        if r in (1,2,3,4,6,8):add(dict(kind="era",model=ni.pack(m),depth=0,coeff=era.count(r)))
    parents=[j for j in archive if temp[j]["depth"]<3 and (arm!="resource_flat" or temp[j]["kind"]=="era")]
    for ids in itertools.chain(((j,) for j in parents),itertools.combinations(parents,2)):
        x=lr.feat(np.column_stack([lr.ev(j,temp,u,cache) for j in ids]));tr=x[lo:mid];mu=tr.mean(0);sd=np.maximum(tr.std(0),.01);q=(x-mu)/sd;f=np.column_stack((np.ones(len(q)),q));a=f[lo:mid];reg=.02*np.eye(a.shape[1]);reg[0,0]=1e-8;w=np.linalg.solve(a.T@a+reg,a.T@y[lo:mid])
        k=add(dict(kind="quad",parents=list(ids),mu=mu.tolist(),sd=sd.tolist(),w=w.tolist(),depth=1+max(temp[j]["depth"] for j in ids),coeff=int(len(w)+2*len(mu))));cache[k]=f@w
    opts=list(dict.fromkeys(opts));scores=[]
    for k in opts:
        p=lr.ev(k,temp,u,cache)[mid:];n=lr.complexity(k,temp);new=sum(temp[j]["coeff"] for j in lr.closure(k,temp) if j not in bank)
        if arm=="mse":score=50*np.log(np.mean((p-y[mid:])**2)+1e-10)+.5*n*np.log(100)
        else:score=-(.004+(high-.004)*np.mean((p>=c[mid:])==(y[mid:]>=c[mid:]))-.010-.000035*n-.0005*new/100)
        scores.append(score)
    k=opts[int(np.argmin(scores))];new={j:temp[j] for j in lr.closure(k,temp) if j not in bank};build=.0005*sum(m["coeff"] for m in new.values());bank.update(new)
    if k is not None and k not in archive and all(np.mean((lr.ev(k,temp,u,cache)[mid:]-lr.ev(j,temp,u,cache)[mid:])**2)>.002 for j in archive):
        archive.append(k)
        if len(archive)>12:archive.pop(0)
    keep=set().union(*(lr.closure(j,bank) for j in [k]+archive));return k,build,float(min(scores)),{j:bank[j] for j in keep}
def run(s,w,high,arm):
    u,y,c=plant(s,w);E=1.6;active=None;archive=[];bank={};history={};logs=[];tr=np.zeros((T,len(COLS)));life=0;predblock=np.zeros(STEP)
    for t in range(T):
        if E<=0:break
        auditcost=build=0.
        if t>=FIRST and t%STEP==0 and arm not in ("zero","oracle") and E>.03:
            start=max(0,t-560);old=active;active,build,score,bank=audit(u[start:t],y[start:t],c[start:t],active,archive,bank,arm,high);auditcost=.012;history.update(bank);logs.append(dict(t=t,root=active,archive=archive.copy(),score=score,build=build))
        if t%STEP==0:
            start=max(0,t-560);stop=min(t+STEP,T);predblock=lr.ev(active,bank,u[start:stop],{})[t-start:]
        pred=float(predblock[t%STEP]) if arm!="oracle" else float(y[t])
        n=lr.complexity(active,bank);arch=set().union(*(lr.closure(j,bank) for j in archive));ac=sum(bank[j]["coeff"] for j in arch)
        choice=pred>=c[t];correct=choice==(y[t]>=c[t]);intake=high if correct else .004;basal=.010;act=.000035*n;sto=.000002*ac
        raw=E+intake-basal-act-sto-auditcost-build;spill=max(0.,raw-2.);newE=min(2.,raw);err=abs(newE-E-intake+basal+act+sto+auditcost+build+spill);E=newE;life=t+1
        tr[t]=[1,E,pred,choice,correct,intake,basal,act,sto,auditcost,build,spill,err,bank[active]["depth"] if active else -1,n,ac]
    q=tr[:life];m=dict(life=life,survive=life==T and E>0,final_energy=float(E),accuracy=float(q[:,4].mean()),intake=float(q[:,5].sum()),compute_cost=float(q[:,7:11].sum()),active_coeff=float(q[:,14].mean()),archive_coeff=float(q[:,15].mean()),deep_fraction=float(np.mean(q[:,13]>=2)),max_depth=int(q[:,13].max()),online_mse=float(np.mean((q[:,2]-y[:life])**2)),completed_deep_phases=int(sum(np.any(q[i*PH:min((i+1)*PH,life),13]>=2) for i in range(7))))
    for ph in range(7):
        qq=q[ph*PH:min((ph+1)*PH,life)];m[f"phase{ph}_accuracy"]=float(qq[:,4].mean()) if len(qq) else 0.;m[f"phase{ph}_ticks"]=len(qq)
    return dict(u=u,y=y,threshold=c,trace=tr,columns=np.array(COLS),logs=np.array(json.dumps(logs)),bank=np.array(json.dumps(history))),m
def job(s,w,high,out):
    rows=[]
    for arm in ARMS:
        a,m=run(s,w,high,arm);f=pathlib.Path(out)/f"{arm}_{w}_s{s}_e{high}.npz";np.savez_compressed(f,**a);rows.append(dict(seed=s,world=w,high=high,arm=arm,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),**m))
    return rows
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",required=True,type=pathlib.Path);a=p.parse_args();a.out.mkdir(exist_ok=True);assert not list(a.out.glob("*.npz"))
    root=pathlib.Path(__file__).resolve().parents[1];start=time.time();commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip();rows=[]
    with cf.ProcessPoolExecutor(max_workers=10) as ex:
        fs={ex.submit(job,s,w,h,str(a.out)):(s,w,h) for s in SEEDS for w in WORLDS for h in SUP}
        for f in cf.as_completed(fs):rows+=f.result();print(len(rows),"/360",fs[f],flush=True)
    out={}
    for h in SUP:
        out[str(h)]={}
        for w in WORLDS:
            out[str(h)][w]={}
            for arm in ARMS:
                q=[r for r in rows if r["world"]==w and r["high"]==h and r["arm"]==arm];assert len(q)==12
                out[str(h)][w][arm]={k:float(np.mean([r[k] for r in q])) for k in q[0] if k not in ("seed","world","high","arm","sha256")}
    result=dict(commit=commit,seconds=time.time()-start,rows=rows,arms=out);(a.out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False));print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2),flush=True)
if __name__=="__main__":main()
