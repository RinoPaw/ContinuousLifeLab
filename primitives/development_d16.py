"""D16: discover local state abstractions from unordered noisy observations."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time
import development_d15 as d15
T=4800;SEEDS=range(478,490);WORLDS=("stable","switch");DIFF=("short","long")
ARMS=("random","replay","history_graph","sensor_graph","oracle_state_graph")
BASAL=.011;PRICE=.004;OPEN=24;HI=.065;LO=.012;REG=.085;K=16
COLS="alive energy action intake cost spill ledger stock0 stock1 timer0 timer1 progress0 progress1 obs0 obs1 fresh0 fresh1 opened decision burst success state next_state sensor_x sensor_y post_x post_y".split()
def rng(s,k):return np.random.default_rng(np.random.SeedSequence([s,k]))
class Graph:
    def __init__(self,arm):
        self.arm=arm;self.centers=[];self.keys={};self.count=np.zeros((K,3,K+1));self.pairs=np.zeros((K,5),int)
    def state(self,x,h,p):
        if self.arm=="oracle_state_graph":return int(p)
        if self.arm=="history_graph":
            k=tuple(h[-2:])
            if k not in self.keys:self.keys[k]=len(self.keys)
            return self.keys[k]
        if not self.centers:
            self.centers.append(x.copy());return 0
        dist=np.linalg.norm(np.array(self.centers)-x,axis=1);j=int(dist.argmin())
        if dist[j]>.35 and len(self.centers)<K:
            self.centers.append(x.copy());return len(self.centers)-1
        self.centers[j]=.9*self.centers[j]+.1*x;return j
    def choose(self,i,r,tie):
        c=self.count;den=c.sum(2,keepdims=True);p=c/np.maximum(den,1e-12);p[:,:,K]+=(den[:,:,0]==0)
        v=np.zeros(K+1);v[K]=1.
        for _ in range(10):v[:K]=.8*(p@v).max(1)
        q=p[i]@v
        return int(np.argmax(tie)) if r<.12 else int(np.argmax(np.where(q>=q.max()-1e-10,tie,-1.)))
    def update(self,i,k,j):
        self.count[i,k]*=.85;self.count[i,k,j]+=1
def run(s,w,d,arm):
    quality,cues,code0,code1=d15.world(s,w,d);g=rng(s,7);angles=np.arange(5)*2*np.pi/5
    centers=np.array([np.column_stack((np.cos(angles),np.sin(angles)))[g.permutation(5)] for _ in range(2)])
    noise=g.normal(0,.08,(T,2,2,2));r=rng(s,4);explore=r.random(T);tie=r.random((T,3));codes=code0.copy()
    R=np.ones(2);timer=np.zeros(2,int);progress=np.zeros(2,int);obs=np.full(2,.4);fresh=np.zeros(2);E=1.6
    envhist=[[],[]];agenthist=[[],[]];known=[None,None];retry=np.zeros(2,bool);graphs=[Graph(arm),Graph(arm)];graph=arm.endswith("graph")
    burst=0;site=-1;steps=0;queue=[];tr=np.zeros((T,len(COLS)));events=[];life=0
    for t in range(T):
        if E<=0:break
        if t==2400 and w=="switch":codes=code1.copy();progress[:]=0;envhist=[[],[]]
        R+=REG*(1-R);obs=.94*obs+.06*.4;fresh*=.94;cue=cues[t];decision=site<0
        if decision:
            est=.7*obs+.3*np.where(cue,.65,.35);hy=np.where(timer>0,HI,LO)*est;a=int(np.argmax(hy));closed=np.flatnonzero(timer==0)
            if len(closed):
                j=int(closed[np.argmax(est[closed])])
                if HI*est[j]>1.4*hy[a]:
                    site=j;burst+=1;steps=0;queue=list(known[j]) if arm=="replay" and known[j] is not None and not retry[j] else []
                    events.append(dict(t=t,event="start",site=site,id=burst))
        si=sn=-1;pre=np.zeros(2);post=np.zeros(2);success=False
        if site>=0:
            i=site;pre=centers[i,progress[i]]+noise[t,i,0]
            if graph:
                # Only the privileged reference receives the hidden prefix index.
                si=graphs[i].state(pre,agenthist[i],progress[i] if arm=="oracle_state_graph" else None)
                graphs[i].pairs[si,progress[i]]+=1
                k=graphs[i].choose(si,explore[t],tie[t])
            elif queue:k=queue.pop(0)
            else:k=int(np.argmax(tie[t]))
            a=2+2*k+i;steps+=1
        i=a%2;potential=R[i]*(1. if quality[t,i] else .25);intake=cost=0.;opened=False
        if a<2:
            opened=bool(timer[i]>0);intake=(HI if opened else LO)*potential;R[i]*=.90 if opened else .975
        else:
            assert timer[i]==0;cost=PRICE;k=(a-2)//2
            envhist[i]=(envhist[i]+[k])[-6:];agenthist[i]=(agenthist[i]+[k])[-6:];seq=tuple(envhist[i]);target=codes[i]
            success=len(seq)>=len(target) and seq[-len(target):]==target
            if success:
                timer[i]=OPEN+1;progress[i]=0;envhist[i]=[]
                if arm=="replay":
                    known[i]=tuple(agenthist[i]);retry[i]=False
                    events.append(dict(t=t,event="acquire",site=i,seq=list(known[i])))
                agenthist[i]=[]
            else:progress[i]=max([0]+[j for j in range(1,len(target)) if len(seq)>=j and seq[-j:]==target[:j]])
            post=centers[i,progress[i]]+noise[t,i,1]
            if graph:
                sn=K if success else graphs[i].state(post,agenthist[i],progress[i] if arm=="oracle_state_graph" else None)
                graphs[i].update(si,k,sn)
            if success or steps>=8:
                if not success and arm=="replay":retry[i]=not retry[i]
                events.append(dict(t=t,event="end",id=burst,success=bool(success),steps=steps));site=-1;queue=[]
        obs[i]=potential;fresh[i]=1.;timer=np.maximum(timer-1,0)
        raw=E+intake-BASAL-cost;spill=max(0.,raw-2.);newE=min(2.,raw);err=abs(newE-E-intake+BASAL+cost+spill);E=newE
        tr[t]=[1,E,a,intake,cost,spill,err,*R,*timer,*progress,*obs,*fresh,opened,decision,burst if a>=2 else -1,success,si,sn,*pre,*post];life=t+1
    q=tr[:life];hits=np.flatnonzero(q[:,20]);pairs=sum(x.pairs.sum() for x in graphs);purity=sum(x.pairs.max(1).sum() for x in graphs)/max(1,pairs)
    m=dict(life=life,survive=bool(life==T and E>0),final_energy=float(E),net=float(q[:,3].sum()-BASAL*life-q[:,4].sum()),openings=len(hits),first_open=int(hits[0]) if len(hits) else T,ever_open=bool(len(hits)),post_openings=int(q[2400:,20].sum()),bursts=burst,manip_fraction=float(np.mean(q[:,2]>=2)),states=int(sum(np.count_nonzero(x.pairs.sum(1)) for x in graphs)),purity=float(purity))
    return dict(trace=tr,quality=quality,cues=cues,code0=np.array(json.dumps(code0)),code1=np.array(json.dumps(code1)),centers=centers,noise=noise,columns=np.array(COLS),events=np.array(json.dumps(events)),counts=np.array([x.count for x in graphs]),pairs=np.array([x.pairs for x in graphs]),prototypes=np.array(json.dumps([np.array(x.centers).tolist() for x in graphs]))),m
def job(s,w,d,out):
    rows=[]
    for arm in ARMS:
        a,m=run(s,w,d,arm);f=pathlib.Path(out)/f"{arm}_{w}_{d}_s{s}.npz";np.savez_compressed(f,**a);rows.append(dict(seed=s,world=w,difficulty=d,arm=arm,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),**m))
    return rows
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",required=True,type=pathlib.Path);a=p.parse_args();a.out.mkdir(exist_ok=True);assert not list(a.out.glob("*.npz"))
    root=pathlib.Path(__file__).resolve().parents[1];start=time.time();commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip();rows=[]
    with cf.ProcessPoolExecutor(max_workers=10) as ex:
        fs={ex.submit(job,s,w,d,str(a.out)):(s,w,d) for s in SEEDS for w in WORLDS for d in DIFF}
        for f in cf.as_completed(fs):rows+=f.result();print(len(rows),"/240",fs[f],flush=True)
    out={}
    for w in WORLDS:
        out[w]={}
        for d in DIFF:
            out[w][d]={}
            for arm in ARMS:
                q=[x for x in rows if x["world"]==w and x["difficulty"]==d and x["arm"]==arm];assert len(q)==12
                out[w][d][arm]={k:float(np.mean([x[k] for x in q])) for k in q[0] if k not in ("seed","world","difficulty","arm","sha256")}
    result=dict(commit=commit,seconds=time.time()-start,rows=rows,arms=out);(a.out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False));print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2),flush=True)
if __name__=="__main__":main()
