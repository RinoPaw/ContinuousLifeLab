"""D12: contextual value learning for costly sensing."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time
T=5600;H=8;SEEDS=range(430,442);HAZ=(.025,.15);PRICES=(.004,.012)
ARMS=("never","random25","always","model_immediate","learn_immediate","learn_delayed","model_delayed")
HIGH=.0135;LOW=.003;BASAL=.0105;PX=.60;PY=.80;PS=.92
COLS="alive energy prior posterior choice correct intake sense_cost spill ledger_error opportunity bought value_diff explore confidence".split()
def rng(s,k):return np.random.default_rng(np.random.SeedSequence([s,k]))
def posterior(p,sign,q):
    a=np.where(sign,q,1-q);b=np.where(sign,1-q,q);return p*a/(p*a+(1-p)*b)
def scalar(p,sign,q):
    a=q if sign else 1-q;b=1-a;return p*a/(p*a+(1-p)*b)
def prob(p,q):return (1-q)+(2*q-1)*p
def reward(p):return LOW+(HIGH-LOW)*(.2+.6*np.maximum(p,1-p))-BASAL
def tables(hazard):
    grid=np.linspace(0,1,1001);v=np.zeros_like(grid)
    def average(p,q,fn):
        a=prob(p,q);return a*fn(posterior(p,True,q))+(1-a)*fn(posterior(p,False,q))
    for k in range(H):
        old=v
        def future(p):
            r=hazard+(1-2*hazard)*p
            return average(r,PX,lambda z:np.interp(z,grid,old))
        v=reward(grid)+average(grid,PY,future)
    base=v;gain=average(grid,PS,lambda p:np.interp(p,grid,base))-base
    immediate=average(grid,PS,reward)-reward(grid)
    return grid,immediate,gain
def world(s,h):
    r=rng(s,1);z=np.empty(T,bool);z[0]=r.random()<.5;flip=r.random(T)<h
    for t in range(1,T):z[t]=z[t-1]^flip[t]
    return z,z^(r.random(T)>PX),z^(r.random(T)>PY),z^(r.random(T)>PS)
def run(s,h,price,arm):
    z,x,y,sensor=world(s,h);grid,imm,gain=tables(h);E=1.6;p=.5;tr=np.zeros((T,len(COLS)));W=np.zeros((2,4));P=np.repeat((10*np.eye(4))[None,:,:],2,axis=0);r=rng(s,4);expl=r.random(T);actr=r.random(T)
    f=np.zeros(4);a=0;blockreward=0.;firstreward=0.;life=0;learn=arm.startswith("learn")
    for t in range(T):
        if E<=0:break
        p=h+(1-2*h)*p if t else p;p=scalar(p,bool(x[t]),PX);prior=p;conf=abs(2*p-1);bought=False;explore=False;diff=0.;opp=t%H==0
        if opp:
            f=np.array([1.,conf,conf**2,conf**3]);blockreward=0.;firstreward=0.
            if arm=="always":a=1
            elif arm=="random25":a=int(actr[t]<.25)
            elif arm.startswith("model"):
                diff=float(np.interp(p,grid,imm if arm=="model_immediate" else gain)-price);a=int(diff>0)
            elif learn:
                diff=float((W[1]-W[0])@f)*.01;explore=bool(expl[t]<.20);a=int(actr[t]<.5) if explore else int(diff>0)
            else:a=0
            a=int(a and E>price);bought=bool(a)
            if bought:p=scalar(p,bool(sensor[t]),PS)
        choice=p>=.5;correct=choice==y[t];intake=HIGH if correct else LOW;cost=price*bought
        raw=E+intake-BASAL-cost;spill=max(0.,raw-2.);newE=min(2.,raw);err=abs(newE-E-intake+BASAL+cost+spill);E=newE
        rr=intake-BASAL-cost;blockreward+=rr
        if opp:firstreward=rr
        p=scalar(p,bool(y[t]),PY)
        if learn and t%H==H-1:
            target=(firstreward if arm=="learn_immediate" else blockreward)/.01
            v=P[a]@f;k=v/(.995+f@v);W[a]+=k*(target-W[a]@f);P[a]=(P[a]-np.outer(k,v))/.995
        tr[t]=[1,E,prior,p,choice,correct,intake,cost,spill,err,opp,bought,diff,explore,conf];life=t+1
    q=tr[:life];m=dict(life=life,survive=life==T and E>0,final_energy=float(E),accuracy=float(q[:,5].mean()),purchases=int(q[:,11].sum()),purchase_rate=float(q[:,11].sum()/q[:,10].sum()),sense_cost=float(q[:,7].sum()),net=float(q[:,6].sum()-BASAL*life-q[:,7].sum()),late_purchase_rate=float(q[-min(800,life):,11].sum()/max(1,q[-min(800,life):,10].sum())))
    return dict(trace=tr,hidden=z,cheap=x,side=y,sensor=sensor,columns=np.array(COLS),W=W,P=P),m
def job(s,h,price,out):
    rows=[]
    for arm in ARMS:
        a,m=run(s,h,price,arm);f=pathlib.Path(out)/f"{arm}_s{s}_h{h}_p{price}.npz";np.savez_compressed(f,**a)
        rows.append(dict(seed=s,hazard=h,price=price,arm=arm,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),**m))
    return rows
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",required=True,type=pathlib.Path);a=p.parse_args();a.out.mkdir(exist_ok=True);assert not list(a.out.glob("*.npz"))
    root=pathlib.Path(__file__).resolve().parents[1];start=time.time();commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip();rows=[]
    with cf.ProcessPoolExecutor(max_workers=10) as ex:
        fs={ex.submit(job,s,h,p,str(a.out)):(s,h,p) for s in SEEDS for h in HAZ for p in PRICES}
        for f in cf.as_completed(fs):rows+=f.result();print(len(rows),"/336",fs[f],flush=True)
    out={}
    for h in HAZ:
        out[str(h)]={}
        for p in PRICES:
            out[str(h)][str(p)]={}
            for arm in ARMS:
                q=[r for r in rows if r["hazard"]==h and r["price"]==p and r["arm"]==arm];assert len(q)==12
                out[str(h)][str(p)][arm]={k:float(np.mean([r[k] for r in q])) for k in q[0] if k not in ("seed","hazard","price","arm","sha256")}
    result=dict(commit=commit,seconds=time.time()-start,rows=rows,arms=out);(a.out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False));print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2),flush=True)
if __name__=="__main__":main()
