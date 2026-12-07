"""D11: scarce resources and paid numerical feedback."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time,itertools
import development_d10 as d10
import latent_routing_9c as lr
import nonlinear_interface_9c as ni
import state_realization_9c as era
T=5600;STEP=100;FIRST=400;SEEDS=range(418,430)
WORLDS=("product","branch");SUP=(.0125,.014)
ARMS=("zero","binary","random25","surprise25","full","oracle")
COLS="alive energy pred choice correct intake basal active_cost storage_cost audit_cost build_cost sense_cost spill ledger_error depth active_coeff archive_coeff purchased side label".split()
PRICE=.0012;BASAL=.0105;LOW=.003
def audit(u,y,wt,side,c,active,archive,bank,high):
    mid=len(u)-100;lo=mid-300;cache={};temp=dict(bank);opts=[None,active]+archive
    def add(m):
        k=lr.ident(m);temp[k]=m;opts.append(k);return k
    X=era.design(u);F=np.column_stack((np.ones(300),X[lo:mid]));w=wt[lo:mid];reg=.05*np.eye(F.shape[1]);reg[0,0]=1e-8
    b,h=np.split(np.linalg.solve(F.T@(w[:,None]*F)+reg,F.T@(w*y[lo:mid])),[1]);ms,_=era.realization(h,float(b[0]))
    for r,m in ms.items():
        if r in (1,2,3,4,6,8):add(dict(kind="era",model=ni.pack(m),depth=0,coeff=era.count(r)))
    parents=[j for j in archive if temp[j]["depth"]<3]
    for ids in itertools.chain(((j,) for j in parents),itertools.combinations(parents,2)):
        x=lr.feat(np.column_stack([lr.ev(j,temp,u,cache) for j in ids]));tr=x[lo:mid];mu=tr.mean(0);sd=np.maximum(tr.std(0),.01);q=(x-mu)/sd;f=np.column_stack((np.ones(len(q)),q));a=f[lo:mid];reg=.02*np.eye(a.shape[1]);reg[0,0]=1e-8
        v=np.linalg.solve(a.T@(w[:,None]*a)+reg,a.T@(w*y[lo:mid]));k=add(dict(kind="quad",parents=list(ids),mu=mu.tolist(),sd=sd.tolist(),w=v.tolist(),depth=1+max(temp[j]["depth"] for j in ids),coeff=int(len(v)+2*len(mu))));cache[k]=f@v
    opts=list(dict.fromkeys(opts));scores=[]
    for k in opts:
        p=lr.ev(k,temp,u,cache)[mid:];n=lr.complexity(k,temp);new=sum(temp[j]["coeff"] for j in lr.closure(k,temp) if j not in bank)
        scores.append(-(LOW+(high-LOW)*np.mean((p>=c[mid:])==side[mid:])-BASAL-.000035*n-.0005*new/100))
    k=opts[int(np.argmin(scores))];new={j:temp[j] for j in lr.closure(k,temp) if j not in bank};build=.0005*sum(m["coeff"] for m in new.values());bank.update(new)
    if k is not None and k not in archive and all(np.mean((lr.ev(k,temp,u,cache)[mid:]-lr.ev(j,temp,u,cache)[mid:])**2)>.002 for j in archive):
        archive.append(k)
        if len(archive)>8:archive.pop(0)
    keep=set().union(*(lr.closure(j,bank) for j in [k]+archive));return k,build,float(min(scores)),{j:bank[j] for j in keep}
def run(s,w,high,arm):
    u,y,c=d10.plant(s,w);E=1.6;active=None;archive=[];bank={};history={};logs=[];tr=np.zeros((T,len(COLS)));life=0;predblock=np.zeros(STEP)
    labels=np.zeros(T);wt=np.ones(T);side=np.zeros(T,bool);r=ni.rng(s,66);randomask=np.zeros(T,bool)
    for t in range(0,T,20):randomask[t+r.choice(20,5,replace=False)]=True
    quota=0
    for t in range(T):
        if E<=0:break
        if t%20==0:quota=5
        auditcost=build=0.
        if t>=FIRST and t%STEP==0 and arm not in ("zero","oracle") and E>.03:
            start=max(0,t-560);active,build,score,bank=audit(u[start:t],labels[start:t],wt[start:t],side[start:t],c[start:t],active,archive,bank,high);auditcost=.012;history.update(bank);logs.append(dict(t=t,root=active,archive=archive.copy(),score=score,build=build))
        if t%STEP==0:
            start=max(0,t-560);stop=min(t+STEP,T);predblock=lr.ev(active,bank,u[start:stop],{})[t-start:]
        pred=float(predblock[t%STEP]) if arm!="oracle" else float(y[t])
        n=lr.complexity(active,bank);arch=set().union(*(lr.closure(j,bank) for j in archive));ac=sum(bank[j]["coeff"] for j in arch)
        choice=pred>=c[t];correct=choice==(y[t]>=c[t]);intake=high if correct else LOW;act=.000035*n;sto=.000002*ac
        side[t]=choice if intake==high else not choice
        raw=E+intake-BASAL-act-sto-auditcost-build
        ask=arm=="full" or (arm=="random25" and randomask[t]) or (arm=="surprise25" and quota>0 and (not correct or 20-t%20<=quota))
        purchased=bool(ask and raw>PRICE)
        if purchased:
            raw-=PRICE;quota-=1;labels[t]=np.clip(y[t],-.18,.18);wt[t]=4.
        else:labels[t]=.18*(2*int(side[t])-1)
        sense=PRICE*purchased;spill=max(0.,raw-2.);newE=min(2.,raw);err=abs(newE-E-intake+BASAL+act+sto+auditcost+build+sense+spill);E=newE;life=t+1
        tr[t]=[1,E,pred,choice,correct,intake,BASAL,act,sto,auditcost,build,sense,spill,err,bank[active]["depth"] if active else -1,n,ac,purchased,side[t],labels[t]]
    q=tr[:life];m=dict(life=life,survive=life==T and E>0,final_energy=float(E),accuracy=float(q[:,4].mean()),intake=float(q[:,5].sum()),compute_cost=float(q[:,7:11].sum()),sense_cost=float(q[:,11].sum()),purchased=int(q[:,17].sum()),active_coeff=float(q[:,15].mean()),archive_coeff=float(q[:,16].mean()),deep_fraction=float(np.mean(q[:,14]>=2)),max_depth=int(q[:,14].max()),net=float(q[:,5].sum()-q[:,6:12].sum()))
    for ph in range(7):
        qq=q[ph*800:min((ph+1)*800,life)];m[f"phase{ph}_accuracy"]=float(qq[:,4].mean()) if len(qq) else 0.;m[f"phase{ph}_ticks"]=len(qq)
    return dict(u=u,y=y,threshold=c,trace=tr,columns=np.array(COLS),logs=np.array(json.dumps(logs)),bank=np.array(json.dumps(history)),randomask=randomask),m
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
        for f in cf.as_completed(fs):rows+=f.result();print(len(rows),"/288",fs[f],flush=True)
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
