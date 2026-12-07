"""D19: predictive history selection in aliased observations."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time
from collections import deque
import development_d15 as d15
T=4800;SEEDS=range(514,526);WORLDS=("parity","blind");ARMS=("instant","history2","history4","adaptive","oracle")
BASAL=.011;PRICE=.004;OPEN=24;HI=.065;LO=.012;REG=.085
COLS="alive energy action intake cost spill ledger stock0 stock1 timer0 timer1 progress0 progress1 obs0 obs1 fresh0 fresh1 opened decision burst success symbol next_symbol depth state".split()
def rng(s,k):return np.random.default_rng(np.random.SeedSequence([s,k]))
class Graph:
    def __init__(self,d):
        self.d=d;self.keys={};self.edges={};self.out={};self.loss=deque(maxlen=96)
    def state(self,o,h):
        k=(int(o),tuple(h[-self.d:]) if self.d else ())
        if k not in self.keys:self.keys[k]=len(self.keys)+1
        return self.keys[k]
    def update(self,i,k,j,o):
        key=(i,k);row=self.out.setdefault(key,np.zeros(3));self.loss.append(float(-np.log((row[o]+.5)/(row.sum()+1.5))));row[o]+=1
        edge=self.edges.setdefault(key,{});edge[j]=edge.get(j,0)+1
    def choose(self,i,r,tie):
        if r<.12:return int(np.argmax(tie))
        n=len(self.keys)+1;src=[];dst=[];wt=[];known=[]
        for (s,a),e in self.edges.items():
            k=3*s+a;known.append(k);total=sum(e.values())
            for j,c in e.items():src.append(k);dst.append(j);wt.append(c/total)
        src=np.array(src,int);dst=np.array(dst,int);wt=np.array(wt);known=np.array(known,int)
        v=np.zeros(n);v[0]=1.
        for _ in range(8):
            q=np.ones(3*n);q[known]=0.;q+=np.bincount(src,weights=wt*v[dst],minlength=3*n);v[1:]=.8*q.reshape(n,3)[1:].max(1)
        q=np.ones(3*n);q[known]=0.;q+=np.bincount(src,weights=wt*v[dst],minlength=3*n);q=q[3*i:3*i+3]
        return int(np.argmax(np.where(q>=q.max()-1e-10,tie,-1.)))
def run(s,w,arm):
    quality,cues,codes,_=d15.world(s,"stable","long");r=rng(s,4);explore=r.random(T);tie=r.random((T,3))
    R=np.ones(2);timer=np.zeros(2,int);progress=np.zeros(2,int);obs=np.full(2,.4);fresh=np.zeros(2);E=1.6
    envhist=[[],[]];history=[[],[]];ds=range(5) if arm=="adaptive" else [dict(instant=0,history2=2,history4=4,oracle=0)[arm]]
    graphs=[{d:Graph(d) for d in ds} for _ in range(2)];depth=np.full(2,0 if arm=="adaptive" else next(iter(ds)),int);steps_seen=np.zeros(2,int)
    site=-1;burst=0;steps=0;tr=np.zeros((T,len(COLS)));life=0;events=[]
    def symbol(p):return int(p if arm=="oracle" else p%2 if w=="parity" else 0)
    for t in range(T):
        if E<=0:break
        R+=REG*(1-R);obs=.94*obs+.06*.4;fresh*=.94;cue=cues[t];decision=site<0
        if decision:
            est=.7*obs+.3*np.where(cue,.65,.35);hy=np.where(timer>0,HI,LO)*est;a=int(np.argmax(hy));closed=np.flatnonzero(timer==0)
            if len(closed):
                j=int(closed[np.argmax(est[closed])])
                if HI*est[j]>1.4*hy[a]:site=j;burst+=1;steps=0
        o=no=si=dep=-1;success=False
        if site>=0:
            i=site;o=symbol(progress[i]);dep=int(depth[i]);states={d:g.state(o,history[i]) for d,g in graphs[i].items()}
            si=states[dep];k=graphs[i][dep].choose(si,explore[t],tie[t]);a=2+2*k+i;steps+=1
        i=a%2;potential=R[i]*(1. if quality[t,i] else .25);intake=cost=0.;opened=False
        if a<2:
            opened=bool(timer[i]>0);intake=(HI if opened else LO)*potential;R[i]*=.90 if opened else .975
        else:
            assert timer[i]==0;cost=PRICE;k=(a-2)//2;envhist[i]=(envhist[i]+[k])[-6:];seq=tuple(envhist[i]);target=codes[i]
            success=len(seq)>=len(target) and seq[-len(target):]==target
            if success:timer[i]=OPEN+1;progress[i]=0;envhist[i]=[]
            else:progress[i]=max([0]+[j for j in range(1,len(target)) if len(seq)>=j and seq[-j:]==target[:j]])
            no=2 if success else symbol(progress[i]);history[i]=(history[i]+[(o,k)])[-4:]
            for d,g in graphs[i].items():
                j=0 if success else g.state(no,history[i])
                # Oracle does not use its predictive loss for selection.
                g.update(states[d],k,j,2 if success else no%2)
            if success:history[i]=[]
            steps_seen[i]+=1
            if arm=="adaptive" and steps_seen[i]%24==0:
                scores=[float(np.mean(graphs[i][d].loss))+.025*d for d in ds];old=depth[i];depth[i]=int(np.argmin(scores));events.append(dict(t=t,site=i,old=int(old),new=int(depth[i]),scores=scores))
            if success or steps>=8:site=-1
        obs[i]=potential;fresh[i]=1.;timer=np.maximum(timer-1,0)
        raw=E+intake-BASAL-cost;spill=max(0.,raw-2.);newE=min(2.,raw);err=abs(newE-E-intake+BASAL+cost+spill);E=newE
        tr[t]=[1,E,a,intake,cost,spill,err,*R,*timer,*progress,*obs,*fresh,opened,decision,burst if a>=2 else -1,success,o,no,dep,si];life=t+1
    q=tr[:life];hit=np.flatnonzero(q[:,20]);man=q[:,2]>=2;deps=q[man,23]
    m=dict(life=life,survive=bool(life==T and E>0),net=float(q[:,3].sum()-BASAL*life-q[:,4].sum()),final_energy=float(E),openings=len(hit),first_open=int(hit[0]) if len(hit) else T,ever_open=bool(len(hit)),mean_depth=float(deps.mean()) if len(deps) else 0.,late_depth=float(deps[-min(100,len(deps)):].mean()) if len(deps) else 0.,stored_states=sum(len(g.keys) for gs in graphs for g in gs.values()),depth_changes=sum(e["old"]!=e["new"] for e in events),manipulations=int(man.sum()))
    return dict(trace=tr,quality=quality,cues=cues,codes=np.array(json.dumps(codes)),columns=np.array(COLS),events=np.array(json.dumps(events)),keys=np.array(json.dumps([{str(d):[[k,v] for k,v in g.keys.items()] for d,g in gs.items()} for gs in graphs]))),m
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
        for f in cf.as_completed(fs):rows+=f.result();print(len(rows),"/120",fs[f],flush=True)
    out={}
    for w in WORLDS:
        out[w]={}
        for arm in ARMS:
            q=[x for x in rows if x["world"]==w and x["arm"]==arm];assert len(q)==12
            out[w][arm]={k:float(np.mean([x[k] for x in q])) for k in q[0] if k not in ("seed","world","arm","sha256")}
    result=dict(commit=commit,seconds=time.time()-start,rows=rows,arms=out);(a.out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False));print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2),flush=True)
if __name__=="__main__":main()
