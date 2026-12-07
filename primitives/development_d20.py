"""D20: deterministic predictive history merging from observed traces."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import numpy as np
import pathlib,json,hashlib,argparse,concurrent.futures as cf,subprocess,time
from collections import deque
import development_d19 as d19
BASE=d19.Graph;SEEDS=range(526,538);WORLDS=d19.WORLDS
ARMS=("history2","history4","trie","merge","oracle")
def tree(episodes):
    lab=[2,0];edges=[{},{}]
    for ep in episodes:
        i=1
        for k,o in ep:
            if k not in edges[i]:
                if o==2:edges[i][k]=0
                else:edges[i][k]=len(lab);lab.append(o);edges.append({})
            j=edges[i][k]
            assert lab[j]==o
            i=j
    return lab,edges
def fold(lab,edges):
    n=len(lab);parent=list(range(n));e=[dict(x) for x in edges]
    def root(p,x):
        while p[x]!=x:x=p[x]
        return x
    def attempt(a,b):
        p=parent.copy();f=[dict(x) for x in e];todo=[(a,b)]
        while todo:
            x,y=todo.pop();x=root(p,x);y=root(p,y)
            if x==y:continue
            if lab[x]!=lab[y]:return None
            p[y]=x
            for k,j in f[y].items():
                if k in f[x]:todo.append((f[x][k],j))
                else:f[x][k]=j
        return p,f
    red={1}
    while True:
        red={root(parent,x) for x in red}
        blue=sorted({root(parent,j) for x in red for j in e[x].values()}-red-{0})
        if not blue:break
        b=blue[0];ok=False
        for a in sorted(red):
            q=attempt(a,b)
            if q is not None:parent,e=q;ok=True;break
        if not ok:red.add(b)
    roots=sorted({root(parent,i) for i in range(n)});ids={x:i for i,x in enumerate(roots)}
    # Goal0, root1 preserved by red merge direction.
    mapping=[ids[root(parent,i)] for i in range(n)]
    return [lab[x] for x in roots],[{k:ids[root(parent,j)] for k,j in e[x].items()} for x in roots],mapping[1]
class Automaton:
    def __init__(self,merge):
        self.merge=merge;self.keys={};self.complete=deque(maxlen=24);self.current=[];self.lab=[2,0];self.edges=[{},{}];self.root=1;self.node=1;self.steps=0;self.rebuilds=[];self.raw=2
    def state(self,o,h):
        return int(o)
    def rebuild(self):
        lab,edges=tree(list(self.complete)+[self.current]);self.raw=len(lab)
        self.lab,self.edges,self.root=fold(lab,edges) if self.merge else (lab,edges,1)
        self.node=self.root
        for k,o in self.current:
            self.node=self.edges[self.node][k];assert self.lab[self.node]==o
        self.keys={(i,):i for i in range(1,len(self.lab))}
        self.rebuilds.append([self.steps,self.raw,len(self.lab)])
    def choose(self,i,r,tie):
        assert self.lab[self.node]==i
        if r<.12:return int(np.argmax(tie))
        n=len(self.lab);dest=np.full((n,3),-1,int)
        for j,e in enumerate(self.edges):
            for k,x in e.items():dest[j,k]=x
        v=np.zeros(n);v[0]=1.
        for _ in range(8):
            q=np.where(dest<0,1.,v[np.maximum(dest,0)]);v[1:]=.8*q[1:].max(1)
        q=np.where(dest[self.node]<0,1.,v[np.maximum(dest[self.node],0)])
        return int(np.argmax(np.where(q>=q.max()-1e-10,tie,-1.)))
    def update(self,i,k,j,o):
        self.steps+=1;self.current.append((int(k),int(o)))
        expected=self.edges[self.node].get(k)
        if o==2:
            self.complete.append(self.current);self.current=[];self.rebuild()
        elif expected is None or self.lab[expected]!=o or self.steps%12==0:self.rebuild()
        else:self.node=expected
def run(s,w,arm):
    if arm not in ("trie","merge"):
        a,m=d19.run(s,w,arm);m.update(raw_states=m["stored_states"],rebuilds=0,mean_reduction=0.);a["automata"]=np.array("[]");return a,m
    gs=[]
    def factory(d):
        g=Automaton(arm=="merge");gs.append(g);return g
    d19.Graph=factory
    try:a,m=d19.run(s,w,"instant")
    finally:d19.Graph=BASE
    # Stored state count excludes goal; final raw count likewise.
    m.update(raw_states=sum(g.raw-1 for g in gs),rebuilds=sum(len(g.rebuilds) for g in gs),mean_reduction=float(np.mean([1-(n-1)/max(1,r-1) for g in gs for _,r,n in g.rebuilds])) if any(g.rebuilds for g in gs) else 0.)
    a["automata"]=np.array(json.dumps([dict(lab=g.lab,edges=g.edges,root=g.root,node=g.node,complete=list(g.complete),current=g.current,rebuilds=g.rebuilds) for g in gs]));return a,m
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
