"""D18: active model discrimination on actual costly actions."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time
import development_d17 as d17
BASE=d17.ContextGraph
K=d17.K;SEEDS=range(502,514);WORLDS=d17.WORLDS
ARMS=("reset","archive","random_probe","active_probe")
class ProbeGraph(BASE):
    def __init__(self,arm):
        super().__init__("archive");self.policy=arm;self.pending=None;self.probes=[];self.last_choice=None
    def compatible(self,ev):
        out=[]
        for key,m in self.models.items():
            if key==self.active:continue
            covered=set();wrong=False
            for i,k,j,_ in ev:
                row=m[i,k];mass=row.sum()
                if mass>=1.5:
                    covered.add((i,k));wrong|=bool(row[j]/mass<.2)
            if not wrong:out.append((len(covered),key))
        return out
    def distrib(self,key,i,k):
        u=np.zeros(K+1);u[:len(self.centers)]=1;u[K]=1;u/=u.sum()
        if key is None:return u
        row=self.models[key][i,k];n=row.sum()
        return .9*row/n+.1*u if n>=1.5 else u
    def scores(self,i):
        ev=self.pending["evidence"];keys=[k for _,k in self.compatible(ev)]+[None]
        weights=np.array([.5/max(1,len(keys)-1)]*(len(keys)-1)+[.5])
        for a,b,d,_ in ev:
            weights*=np.array([max(1e-6,self.distrib(k,a,b)[d]) for k in keys])
            weights/=weights.sum()
        def entropy(x):return -np.sum(x*np.log(np.maximum(x,1e-15)),axis=-1)
        result=[]
        for k in range(3):
            ps=np.array([self.distrib(j,i,k) for j in keys]);result.append(float(entropy(weights@ps)-weights@entropy(ps)))
        return np.array(result)
    def choose(self,i,r,tie):
        if self.pending is None:return super().choose(i,r,tie)
        scores=self.scores(i)
        k=int(np.argmax(tie)) if self.policy=="random_probe" else int(np.argmax(np.where(scores>=scores.max()-1e-10,tie,-1.)))
        self.last_choice=dict(state=int(i),action=k,scores=scores.tolist());return k
    def finish(self,ev,t,reason):
        old=self.active;match=[x for x in self.compatible(ev) if x[0]>=2];recall=bool(match)
        if recall:self.active=max(match)[1]
        else:
            self.serial+=1;self.active=self.serial;self.models[self.active]=np.zeros_like(self.count)
            if len(self.models)>6:del self.models[min(k for k in self.models if k!=self.active)]
        self.count=self.models[self.active]
        for a,b,d,_ in ev:self.update_row(self.count,a,b,d)
        record=dict(t=t,old=old,new=self.active,recall=recall,evidence=[list(x) for x in ev],reason=reason,probe_steps=0 if self.pending is None else self.pending["steps"])
        self.events.append(record)
        if self.pending is not None:self.pending["end"]=t;self.pending["selected"]=self.active;self.pending["recall"]=recall;self.pending["reason"]=reason
        self.pending=None;self.evidence=[];return 1,int(recall)
    def update(self,i,k,j,t):
        if self.pending is not None:
            p=self.pending;p["evidence"].append((i,k,j,False));p["steps"]+=1
            p["actions"].append(dict(t=t,next_state=int(j),**self.last_choice))
            if not self.compatible(p["evidence"]):return self.finish(p["evidence"],t,"contradicted")
            if p["steps"]>=4:return self.finish(p["evidence"],t,"budget")
            return 0,0
        row=self.count[i,k];mass=row.sum();bad=bool(mass>=1.5 and row[j]/mass<.2)
        self.evidence=(self.evidence+[(i,k,j,bad)])[-6:]
        if sum(x[3] for x in self.evidence)<2:
            self.update_row(self.count,i,k,j);return 0,0
        ev=self.evidence[next(n for n,x in enumerate(self.evidence) if x[3]):]
        if not self.compatible(ev):return self.finish(ev,t,"no_candidate")
        self.pending=dict(start=t,old=self.active,evidence=ev.copy(),steps=0,actions=[]);self.probes.append(self.pending)
        return 0,0
def run(s,w,arm):
    gs=[]
    def factory(mode):
        g=ProbeGraph(mode) if mode.endswith("_probe") else BASE(mode);gs.append(g);return g
    d17.ContextGraph=factory
    try:a,m=d17.run(s,w,arm)
    finally:d17.ContextGraph=BASE
    probes=[getattr(g,"probes",[]) for g in gs];a["probes"]=np.array(json.dumps(probes));m.update(probe_windows=sum(map(len,probes)),probe_steps=sum(p["steps"] for ps in probes for p in ps),probe_completed=sum("end" in p for ps in probes for p in ps),probe_recalled=sum(p.get("recall",False) for ps in probes for p in ps))
    return a,m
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
