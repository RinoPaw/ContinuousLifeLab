"""D21: exact hypothesis filtering with action-conditioned predictive tests."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time,itertools
import development_d19 as d19
BASE=d19.Graph;SEEDS=range(538,550);WORLDS=d19.WORLDS
ARMS=("history2","goal","info1","info5","oracle")
WORDS=list(itertools.chain.from_iterable(itertools.product(range(3),repeat=l) for l in range(2,6)))
N=len(WORDS);L=np.array([len(x) for x in WORDS]);TRANS=np.zeros((N,5,3),int)
for i,w in enumerate(WORDS):
    for p in range(len(w)):
        for k in range(3):
            seq=w[:p]+(k,)
            TRANS[i,p,k]=max([0]+[j for j in range(1,len(w)+1) if len(seq)>=j and seq[-j:]==w[:j]])
class Hypotheses:
    def __init__(self,mode,world):
        self.mode=mode;self.world=world;self.ids=np.arange(N);self.p=np.zeros(N,int);self.keys={};self.log=[];self.steps=0;self.singleton=None;self.first=None
    def state(self,o,h):
        return len(self.ids)
    def observed(self,p,ids):
        return np.where(p==L[ids],2,p%2 if self.world=="parity" else 0)
    def choose(self,i,r,tie):
        assert len(self.ids)>0;ids=self.ids;nextp=TRANS[ids,self.p];goal=(.8**(L[ids,None]-nextp)).mean(0)
        score=goal.copy()
        if len(ids)>1 and self.mode!="goal":
            horizon=1 if self.mode=="info1" else 5
            p=self.p[:,None];stopped=np.zeros_like(p,bool);out=np.zeros_like(p);best=np.zeros(3)
            for h in range(1,horizon+1):
                p=TRANS[ids[:,None,None],p[:,:,None],np.arange(3)[None,None,:]].reshape(len(ids),-1)
                stopped=np.repeat(stopped,3,axis=1)|(p==L[ids,None])
                sym=np.where(stopped,2,p%2 if self.world=="parity" else 0)
                out=np.repeat(out,3,axis=1)*3+sym
                p=np.where(stopped,0,p)
                n=3**h;bins=np.bincount((out+np.arange(n)[None,:]*n).ravel(),minlength=n*n).reshape(n,n)/len(ids)
                ent=-np.sum(bins*np.log(np.maximum(bins,1e-15)),axis=1)
                best=np.maximum(best,ent.reshape(3,-1).max(1)/h)
            score=best+.15*goal
        k=int(np.argmax(tie)) if r<.12 else int(np.argmax(np.where(score>=score.max()-1e-10,tie,-1.)))
        self.last=dict(k=k,goal=goal.tolist(),score=score.tolist(),explore=bool(r<.12));return k
    def update(self,i,k,j,o):
        before=len(self.ids);assert i==before
        nxt=TRANS[self.ids,self.p,k];pred=self.observed(nxt,self.ids);match=pred==o
        self.ids=self.ids[match];self.p=nxt[match];assert len(self.ids)>0
        if o==2:self.p[:]=0
        self.steps+=1
        if len(self.ids)==1 and self.singleton is None:self.singleton=self.steps
        if o==2 and self.first is None:self.first=self.steps
        if before>1:self.log.append(dict(step=self.steps,before=before,after=len(self.ids),obs=int(o),**self.last))
def run(s,w,arm):
    if arm in ("history2","oracle"):
        a,m=d19.run(s,w,arm);a["hypotheses"]=np.array("[]");m.update(final_candidates=0,identified_sites=0,identify_steps=0.,first_success_steps=0.);return a,m
    gs=[]
    def factory(d):
        g=Hypotheses(arm,w);gs.append(g);return g
    d19.Graph=factory
    try:a,m=d19.run(s,w,"instant")
    finally:d19.Graph=BASE
    m.update(final_candidates=sum(len(g.ids) for g in gs),identified_sites=sum(len(g.ids)==1 for g in gs),identify_steps=float(np.mean([g.singleton if g.singleton is not None else 4800 for g in gs])),first_success_steps=float(np.mean([g.first if g.first is not None else 4800 for g in gs])))
    a["hypotheses"]=np.array(json.dumps([dict(ids=g.ids.tolist(),p=g.p.tolist(),singleton=g.singleton,first=g.first,steps=g.steps,log=g.log) for g in gs]));return a,m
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
            q=[r for r in rows if r["world"]==w and r["arm"]==arm];assert len(q)==12
            out[w][arm]={k:float(np.mean([r[k] for r in q])) for k in q[0] if k not in ("seed","world","arm","sha256")}
    result=dict(commit=commit,seconds=time.time()-start,rows=rows,arms=out);(a.out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False));print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2),flush=True)
if __name__=="__main__":main()
