"""D22: generate locally revised transition models after prediction contradictions."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time
import development_d21 as d21
import development_d19 as d19
import development_d15 as d15
T=4800;SEEDS=range(550,562);WORLDS=("suffix","edit1","edit2")
ARMS=("history2","fixed_suffix","expanded","grow","oracle_state")
BASAL=.011;PRICE=.004;OPEN=24;HI=.065;LO=.012;REG=.085
COLS=d19.COLS+" candidates min_errors expanded prediction_error".split()
N=d21.N;BASE=d21.TRANS;L=d21.L
def edits(tr,l,word):
    return [(p,k,v) for p in range(1,l) for k in range(3) if k!=word[p] for v in range(p+1) if v!=tr[p,k]]
def make_family():
    rows=[x.copy() for x in BASE];length=L.tolist();meta=[(i,()) for i in range(N)]
    for i,w in enumerate(d21.WORDS):
        for p,k,v in edits(BASE[i],len(w),w):
            x=BASE[i].copy();x[p,k]=v;rows.append(x);length.append(len(w));meta.append((i,(p,k,v)))
    return np.array(rows),np.array(length),meta
F,FL,META=make_family();M=len(F)
def rng(s,k):return np.random.default_rng(np.random.SeedSequence([s,k]))
def world(s,w):
    q,c,codes,_=d15.world(s,"stable","long");r=rng(s,22);true=[];mods=[]
    for word in codes:
        i=d21.WORDS.index(tuple(word));tr=BASE[i].copy();options=edits(tr,len(word),word);chosen=[]
        for _ in range(0 if w=="suffix" else 1 if w=="edit1" else 2):
            p,k,v=options[int(r.integers(len(options)))];tr[p,k]=v;chosen.append([p,k,v]);options=[x for x in options if x[:2]!=(p,k)]
        true.append(tr);mods.append(chosen)
    return q,c,codes,np.array(true),mods
class Model:
    def __init__(self,mode):
        self.mode=mode;self.size=M if mode=="expanded" else N;self.p=np.zeros(self.size,int);self.err=np.zeros(self.size,int);self.history=[];self.expansion=None;self.logs=[]
    def apply(self,k,o):
        p=F[:self.size][np.arange(self.size),self.p,k];pred=np.where(p==FL[:self.size],2,p%2);self.err+=(pred!=o)
        self.p=np.where((o==2)|(p==FL[:self.size]),0,p)
    def choose(self,r,tie):
        ids=np.flatnonzero(self.err==self.err.min());p=F[ids,self.p[ids]];obs=np.where(p==FL[ids,None],2,p%2);goal=(.8**(FL[ids,None]-p)).mean(0);probs=np.array([(obs==o).mean(0) for o in range(3)]);ent=-(probs*np.log(np.maximum(probs,1e-15))).sum(0);score=ent+.15*goal;k=int(np.argmax(tie)) if r<.12 else int(np.argmax(np.where(score>=score.max()-1e-10,tie,-1.)));self.last=(len(ids),int(self.err.min()),probs[:,k],score,k,bool(r<.12));return k
    def update(self,k,o,t):
        before,err,pr,score,chosen,explore=self.last;self.history.append((k,o));self.apply(k,o)
        if self.mode=="grow" and self.size==N and self.err.min()>0:
            self.size=M;self.p=np.zeros(M,int);self.err=np.zeros(M,int)
            for a,b in self.history:self.apply(a,b)
            self.expansion=t
        n=int((self.err==self.err.min()).sum());pe=1-float(pr[o]);self.logs.append(dict(t=t,before=before,after=n,min_before=err,min_after=int(self.err.min()),size=self.size,k=k,o=o,probs=pr.tolist(),score=score.tolist(),explore=explore));return n,int(self.err.min()),int(self.size==M),pe
def run(s,w,arm):
    quality,cues,codes,trans,mods=world(s,w);r=rng(s,4);explore=r.random(T);tie=r.random((T,3));length=np.array([len(x) for x in codes])
    R=np.ones(2);timer=np.zeros(2,int);progress=np.zeros(2,int);obs=np.full(2,.4);fresh=np.zeros(2);E=1.6;history=[[],[]]
    structured=arm in ("fixed_suffix","expanded","grow");graphs=[Model(arm),Model(arm)] if structured else [d19.Graph(2 if arm=="history2" else 0) for _ in range(2)]
    site=-1;burst=0;steps=0;tr=np.zeros((T,len(COLS)));life=0
    for t in range(T):
        if E<=0:break
        R+=REG*(1-R);obs=.94*obs+.06*.4;fresh*=.94;cue=cues[t];decision=site<0
        if decision:
            est=.7*obs+.3*np.where(cue,.65,.35);hy=np.where(timer>0,HI,LO)*est;a=int(np.argmax(hy));closed=np.flatnonzero(timer==0)
            if len(closed):
                j=int(closed[np.argmax(est[closed])])
                if HI*est[j]>1.4*hy[a]:site=j;burst+=1;steps=0
        o=no=si=dep=-1;success=False;nc=me=ex=pe=0
        if site>=0:
            i=site;o=int(progress[i] if arm=="oracle_state" else progress[i]%2);g=graphs[i]
            if structured:k=g.choose(explore[t],tie[t]);si=g.last[0];dep=0
            else:si=g.state(o,history[i]);k=g.choose(si,explore[t],tie[t]);dep=g.d
            a=2+2*k+i;steps+=1
        i=a%2;potential=R[i]*(1. if quality[t,i] else .25);intake=cost=0.;opened=False
        if a<2:
            opened=bool(timer[i]>0);intake=(HI if opened else LO)*potential;R[i]*=.90 if opened else .975
        else:
            assert timer[i]==0;cost=PRICE;k=(a-2)//2;g=graphs[i];p=int(trans[i,progress[i],k]);success=p==length[i]
            if success:timer[i]=OPEN+1;p=0
            progress[i]=p;no=2 if success else p if arm=="oracle_state" else p%2
            if structured:nc,me,ex,pe=g.update(k,no,t)
            else:
                history[i]=(history[i]+[(o,k)])[-4:];j=0 if success else g.state(no,history[i]);g.update(si,k,j,2 if success else no%2)
            if success:history[i]=[]
            if success or steps>=8:site=-1
        obs[i]=potential;fresh[i]=1.;timer=np.maximum(timer-1,0)
        raw=E+intake-BASAL-cost;spill=max(0.,raw-2.);newE=min(2.,raw);err=abs(newE-E-intake+BASAL+cost+spill);E=newE
        tr[t]=[1,E,a,intake,cost,spill,err,*R,*timer,*progress,*obs,*fresh,opened,decision,burst if a>=2 else -1,success,o,no,dep,si,nc,me,ex,pe];life=t+1
    q=tr[:life];hit=np.flatnonzero(q[:,20]);man=q[:,2]>=2;logs=[];exact=0;unique=0
    if structured:
        for i,g in enumerate(graphs):
            ids=np.flatnonzero(g.err==g.err.min());match=(FL[ids]==length[i]) & np.all(F[ids]==trans[i],axis=(1,2));exact+=int(match.any());unique+=int(len(ids)==1 and match.any());logs.append(dict(size=g.size,expansion=g.expansion,ids=ids.tolist(),min_errors=int(g.err.min()),history=g.history,logs=g.logs))
    m=dict(life=life,survive=bool(life==T and E>0),net=float(q[:,3].sum()-BASAL*life-q[:,4].sum()),final_energy=float(E),openings=len(hit),first_open=int(hit[0]) if len(hit) else T,manipulations=int(man.sum()),expanded_sites=sum(g.expansion is not None for g in graphs) if structured else 0,exact_sites=exact,unique_sites=unique,final_errors=sum(int(g.err.min()) for g in graphs) if structured else 0,final_candidates=sum(len(x["ids"]) for x in logs),prediction_error=float(q[man,28].mean()) if structured and man.any() else 0.)
    return dict(trace=tr,quality=quality,cues=cues,codes=np.array(json.dumps(codes)),trans=trans,mods=np.array(json.dumps(mods)),columns=np.array(COLS),models=np.array(json.dumps(logs))),m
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
        for f in cf.as_completed(fs):rows+=f.result();print(len(rows),"/180",fs[f],flush=True)
    out={}
    for w in WORLDS:
        out[w]={}
        for arm in ARMS:
            q=[r for r in rows if r["world"]==w and r["arm"]==arm];assert len(q)==12
            out[w][arm]={k:float(np.mean([r[k] for r in q])) for k in q[0] if k not in ("seed","world","arm","sha256")}
    result=dict(commit=commit,seconds=time.time()-start,family_size=M,rows=rows,arms=out);(a.out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False));print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2),flush=True)
if __name__=="__main__":main()
