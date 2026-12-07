"""D17: context-specific local transition graphs with surprise-triggered recall."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time
import development_d16 as d16
import development_d15 as d15
T=4800;PH=1600;SEEDS=range(490,502);WORLDS=("stable","ABA","ABC")
ARMS=("slow","fast","reset","archive")
BASAL=.011;PRICE=.004;OPEN=24;HI=.065;LO=.012;REG=.085;K=16
COLS=d16.COLS+" context switch_event recall_event".split()
def rng(s,k):return np.random.default_rng(np.random.SeedSequence([s,k]))
def world(s,w):
    q,c,A,B=d15.world(s,"switch","long");r=rng(s,18);C=[]
    for i in range(2):
        z=tuple(int(x) for x in r.integers(0,3,int(r.integers(4,6))))
        while z in (A[i],B[i]):z=tuple(int(x) for x in r.integers(0,3,int(r.integers(4,6))))
        C.append(z)
    return q,c,[A,A,A] if w=="stable" else [A,B,A] if w=="ABA" else [A,B,C]
class ContextGraph(d16.Graph):
    def __init__(self,arm):
        super().__init__("sensor_graph");self.mode=arm;self.models={0:self.count};self.active=0;self.serial=0;self.evidence=[];self.events=[]
    def update_row(self,c,i,k,j):
        c[i,k]*=.35 if self.mode=="fast" else .85;c[i,k,j]+=1
    def update(self,i,k,j,t):
        c=self.count;row=c[i,k];mass=row.sum();bad=bool(mass>=1.5 and row[j]/mass<.2)
        self.evidence=(self.evidence+[(i,k,j,bad)])[-6:]
        trigger=self.mode in ("reset","archive") and sum(x[3] for x in self.evidence)>=2
        if not trigger:
            self.update_row(c,i,k,j);return 0,0
        start=next(n for n,x in enumerate(self.evidence) if x[3]);ev=self.evidence[start:];old=self.active;match=[]
        if self.mode=="archive":
            for key,m in self.models.items():
                if key==old:continue
                covered=0;wrong=0
                for a,b,d,_ in ev:
                    row=m[a,b];n=row.sum()
                    if n>=1.5:
                        covered+=1;wrong+=int(row[d]/n<.2)
                if covered>=2 and wrong==0:match.append((covered,key))
        recall=bool(match)
        if recall:self.active=max(match)[1]
        else:
            self.serial+=1;self.active=self.serial;self.models[self.active]=np.zeros_like(c)
            if self.mode=="reset":self.models={self.active:self.models[self.active]}
            elif len(self.models)>6:del self.models[min(k for k in self.models if k!=self.active)]
        self.count=self.models[self.active]
        for a,b,d,_ in ev:self.update_row(self.count,a,b,d)
        self.events.append(dict(t=t,old=old,new=self.active,recall=recall,evidence=[list(x) for x in ev]));self.evidence=[]
        return 1,int(recall)
def run(s,w,arm):
    quality,cues,codes=world(s,w);g=rng(s,7);angles=np.arange(5)*2*np.pi/5
    centers=np.array([np.column_stack((np.cos(angles),np.sin(angles)))[g.permutation(5)] for _ in range(2)])
    noise=g.normal(0,.08,(T,2,2,2));r=rng(s,4);explore=r.random(T);tie=r.random((T,3));code=codes[0]
    R=np.ones(2);timer=np.zeros(2,int);progress=np.zeros(2,int);obs=np.full(2,.4);fresh=np.zeros(2);E=1.6
    envhist=[[],[]];graphs=[ContextGraph(arm),ContextGraph(arm)]
    burst=0;site=-1;steps=0;tr=np.zeros((T,len(COLS)));life=0
    for t in range(T):
        if E<=0:break
        if t in (PH,2*PH) and codes[t//PH]!=code:code=codes[t//PH];progress[:]=0;envhist=[[],[]]
        R+=REG*(1-R);obs=.94*obs+.06*.4;fresh*=.94;cue=cues[t];decision=site<0
        if decision:
            est=.7*obs+.3*np.where(cue,.65,.35);hy=np.where(timer>0,HI,LO)*est;a=int(np.argmax(hy));closed=np.flatnonzero(timer==0)
            if len(closed):
                j=int(closed[np.argmax(est[closed])])
                if HI*est[j]>1.4*hy[a]:site=j;burst+=1;steps=0
        si=sn=ctx=-1;pre=np.zeros(2);post=np.zeros(2);success=False;sw=rec=0
        if site>=0:
            i=site;pre=centers[i,progress[i]]+noise[t,i,0]
            si=graphs[i].state(pre,[],None);graphs[i].pairs[si,progress[i]]+=1;ctx=graphs[i].active
            k=graphs[i].choose(si,explore[t],tie[t]);a=2+2*k+i;steps+=1
        i=a%2;potential=R[i]*(1. if quality[t,i] else .25);intake=cost=0.;opened=False
        if a<2:
            opened=bool(timer[i]>0);intake=(HI if opened else LO)*potential;R[i]*=.90 if opened else .975
        else:
            assert timer[i]==0;cost=PRICE;k=(a-2)//2;envhist[i]=(envhist[i]+[k])[-6:];seq=tuple(envhist[i]);target=code[i]
            success=len(seq)>=len(target) and seq[-len(target):]==target
            if success:timer[i]=OPEN+1;progress[i]=0;envhist[i]=[]
            else:progress[i]=max([0]+[j for j in range(1,len(target)) if len(seq)>=j and seq[-j:]==target[:j]])
            post=centers[i,progress[i]]+noise[t,i,1];sn=K if success else graphs[i].state(post,[],None);sw,rec=graphs[i].update(si,k,sn,t)
            if success or steps>=8:site=-1
        obs[i]=potential;fresh[i]=1.;timer=np.maximum(timer-1,0)
        raw=E+intake-BASAL-cost;spill=max(0.,raw-2.);newE=min(2.,raw);err=abs(newE-E-intake+BASAL+cost+spill);E=newE
        tr[t]=[1,E,a,intake,cost,spill,err,*R,*timer,*progress,*obs,*fresh,opened,decision,burst if a>=2 else -1,success,si,sn,*pre,*post,ctx,sw,rec];life=t+1
    q=tr[:life];m=dict(life=life,survive=bool(life==T and E>0),final_energy=float(E),net=float(q[:,3].sum()-BASAL*life-q[:,4].sum()),openings=int(q[:,20].sum()),splits=int(q[:,28].sum()),recalls=int(q[:,29].sum()),contexts=sum(len(g.models) for g in graphs))
    for j in range(3):
        a=q[j*PH:(j+1)*PH];hits=np.flatnonzero(a[:,20]);m[f"open{j}"]=int(len(hits));m[f"latency{j}"]=int(hits[0]) if len(hits) else PH;m[f"ticks{j}"]=len(a);m[f"recall{j}"]=int(a[:,29].sum());m[f"split{j}"]=int(a[:,28].sum())
    return dict(trace=tr,quality=quality,cues=cues,codes=np.array(json.dumps(codes)),centers=centers,noise=noise,columns=np.array(COLS),events=np.array(json.dumps([g.events for g in graphs])),models=np.array(json.dumps([{str(k):v.tolist() for k,v in g.models.items()} for g in graphs])),pairs=np.array([g.pairs for g in graphs])),m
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
        for f in cf.as_completed(fs):rows+=f.result();print(len(rows),"/144",fs[f],flush=True)
    out={}
    for w in WORLDS:
        out[w]={}
        for arm in ARMS:
            q=[x for x in rows if x["world"]==w and x["arm"]==arm];assert len(q)==12
            out[w][arm]={k:float(np.mean([x[k] for x in q])) for k in q[0] if k not in ("seed","world","arm","sha256")}
    result=dict(commit=commit,seconds=time.time()-start,rows=rows,arms=out);(a.out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False));print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2),flush=True)
if __name__=="__main__":main()
