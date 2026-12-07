"""D9 renewable computational availability under local maintenance."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time
N=4;T=3600;SEEDS=range(346,358);SUP=(.008,.016)
ARMS=("ring_task","ring_separate","ring_coupled","self_coupled","broken_coupled")
COLS="request success stages maintenance mean_capacity active all_active mean_energy energy_error capacity_error task_energy maint_energy spill_material".split()
def rng(s,k):return np.random.default_rng(np.random.SeedSequence([s,k]))
def op(i,x):
    if i==0:return x^0xa5
    if i==1:return ((x<<1)|(x>>7))&255
    if i==2:return ((x>>4)|(x<<4))&255 if x&1 else x^255
    l=((x<<1)|(x>>7))&255;r=(x>>1)|((x&1)<<7);return (x&l)|(x&r)|(l&r)
def ref(start,length,x):
    b=np.array([(x>>i)&1 for i in range(8)],dtype=np.uint8)
    for j in range(length):
        k=(start+j)%4
        if k==0:b^=np.array([1,0,1,0,0,1,0,1],dtype=np.uint8)
        elif k==1:b=np.roll(b,1)
        elif k==2:b=np.roll(b,4) if b[0] else 1-b
        else:b=(b+np.roll(b,1)+np.roll(b,-1)>=2).astype(np.uint8)
    return int(b@2**np.arange(8))
REF=np.array([[[ref(i,k,x) for x in range(256)] for k in range(1,5)] for i in range(4)],dtype=np.uint8)
def run(s,supply,arm):
    a=np.full(N,.7);E=np.full(N,.25);r=rng(s,1);req=r.random(T)<np.repeat([.9,.15,.9],1200);starts=r.integers(0,4,T);lens=r.integers(1,5,T);xs=r.integers(0,256,T);dummy=r.integers(0,256,(T,N));order=np.argsort(r.random((T,N)),axis=1)
    shock=rng(s,2).integers(0,4,3);targets=np.arange(4) if arm=="self_coupled" else (np.arange(4)+1)%4
    if arm=="broken_coupled":targets[-1]=-1
    tr=np.zeros((T,len(COLS)));caps=np.empty((T,4));en=np.empty((T,4));outputs=np.full(T,-1,int);calls=np.zeros((T,4,2),np.uint8)
    for t in range(T):
        olda=a.sum();olde=E.sum();lost=0.
        if t in (1000,2200,2800):
            j=shock[(1000,2200,2800).index(t)];ids=[j] if t!=2800 else [j,(j+1)%4];lost=a[ids].sum();a[ids]=0
        decay=.004*a;a-=decay;raw=E+supply;espill=np.maximum(raw-.5,0).sum();E=np.minimum(raw,.5)
        taskn=0;maintn=0;produced=0.;spill=0.
        def call(i,x,maintenance):
            nonlocal produced,spill
            if a[i]<.05 or E[i]<.02:return None
            a[i]-=.008;E[i]-=.02;calls[t,i,int(maintenance)]+=1
            out=op(i,int(x));j=targets[i]
            if j>=0 and (maintenance or arm!="ring_separate"):
                produced+=.025;v=a[j]+.025;spill+=max(v-1,0);a[j]=min(1.,v)
            return out
        success=0
        if req[t]:
            x=int(xs[t]);start=int(starts[t]);length=int(lens[t])
            for k in range(length):
                out=call((start+k)%4,x,False)
                if out is None:break
                x=out;taskn+=1
            if taskn==length:
                assert x==REF[start,length-1,xs[t]];outputs[t]=x;success=1
        if arm!="ring_task":
            for i in order[t]:
                j=targets[i]
                if j>=0 and a[j]<.45 and call(i,dummy[t,i],True) is not None:maintn+=1
        ee=abs(E.sum()-olde-4*supply+espill+.02*(taskn+maintn));ae=abs(a.sum()-olda+lost+decay.sum()+.008*(taskn+maintn)-produced+spill)
        assert ee<1e-9 and ae<1e-9 and a.min()>=0 and E.min()>=-1e-10
        tr[t]=[req[t],success,taskn,maintn,a.mean(),(a>=.05).mean(),np.all(a>=.05),E.mean(),ee,ae,.02*taskn,.02*maintn,spill];caps[t]=a;en[t]=E
    m={}
    for key,sl in (("high",slice(600,1000)),("low",slice(1600,2000)),("post1",slice(1000,1200)),("post2",slice(2200,2400)),("post3",slice(2800,3000)),("late",slice(3300,3600)),("all",slice(None))):
        q=tr[sl];m.update({key+"_success":float(q[:,1].sum()/max(1,q[:,0].sum())),key+"_cap":float(q[:,4].mean()),key+"_all_active":float(q[:,6].mean()),key+"_task":float(q[:,2].sum()),key+"_maint":float(q[:,3].sum())})
    m["final_active"]=int((a>=.05).sum());m["total_energy"]=float(tr[:,10:12].sum())
    return dict(trace=tr,capacity=caps,energy=en,outputs=outputs,requests=req,starts=starts,lengths=lens,inputs=xs,calls=calls,shock=shock,columns=np.array(COLS)),m
def job(s,supply,out):
    rows=[]
    for arm in ARMS:
        a,m=run(s,supply,arm);f=pathlib.Path(out)/f"{arm}_s{s}_e{supply}.npz";np.savez_compressed(f,**a)
        rows.append(dict(seed=s,supply=supply,arm=arm,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),**m))
    return rows
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",required=True,type=pathlib.Path);a=p.parse_args();a.out.mkdir(exist_ok=True);assert not list(a.out.glob("*.npz"))
    root=pathlib.Path(__file__).resolve().parents[1];start=time.time();commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip();rows=[]
    with cf.ProcessPoolExecutor(max_workers=10) as ex:
        fs={ex.submit(job,s,c,str(a.out)):(s,c) for s in SEEDS for c in SUP}
        for f in cf.as_completed(fs):rows+=f.result();print(len(rows),"/120",fs[f],flush=True)
    out={}
    for c in SUP:
        out[str(c)]={}
        for arm in ARMS:
            q=[r for r in rows if r["supply"]==c and r["arm"]==arm];assert len(q)==12
            out[str(c)][arm]={k:float(np.mean([r[k] for r in q])) for k in q[0] if k not in ("seed","supply","arm","sha256")}
    result=dict(commit=commit,seconds=time.time()-start,rows=rows,arms=out);(a.out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False));print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2),flush=True)
if __name__=="__main__":main()
