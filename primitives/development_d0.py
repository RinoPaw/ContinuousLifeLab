"""D0: exploratory temporary spontaneous activity scaffold."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import numpy as np
import argparse, pathlib, json, hashlib, subprocess, time, concurrent.futures as cf
N=48; PRE=3000; TRAIN=2000; TEST=1000; LAG=10
SEEDS=range(146,154)
ARMS=("random","aligned","fixed_permuted","tick_shuffled")
def rng(s,t):return np.random.default_rng(np.random.SeedSequence([s,t]))
def field(s,tag,n):
    r=rng(s,tag);v=np.full(N,-1.2);w=np.full(N,-.62);a=np.empty((n,N))
    for t in range(n):
        lap=np.roll(v,1)+np.roll(v,-1)-2*v
        v1=v+.1*(v-v**3/3-w+.25+.8*lap)+.30*np.sqrt(.1)*r.normal(size=N)
        w+=.1*.08*(v+.7-.8*w);v=v1
        a[t]=np.tanh(v+1)
    assert np.isfinite(a).all()
    return a
def ar(s,tag,n):
    r=rng(s,tag);v=r.normal(size=N);a=np.empty((n,N))
    for t in range(n):
        v=.9*v+np.sqrt(1-.9**2)*r.normal(size=N);a[t]=np.tanh(v)
    return a
def norm(w):
    return .85*w/max(np.linalg.norm(w,2),1e-12)
def develop(w,stream,s,arm):
    W=w.copy();h=np.zeros(N);mu=np.zeros(N);r=rng(s,11);perm=r.permutation(N)
    if arm=="random":return W
    for t,x in enumerate(stream):
        if arm=="fixed_permuted":x=x[perm]
        elif arm=="tick_shuffled":x=x[r.permutation(N)]
        h=.8*h+.2*np.tanh(W@h+x)
        mu+=.01*(h-mu);d=h-mu
        W=.998*W+.002*np.outer(d,d);np.fill_diagonal(W,0.)
        if (t+1)%20==0:W=norm(W)
    return W
def probe(W,train,test):
    R=np.zeros((N,N+1));errors=[]
    for phase,seq in enumerate((train,test)):
        h=np.zeros(N);q=np.zeros((LAG,N+1));loss=[];scale=[]
        for t,x in enumerate(seq):
            h=.8*h+.2*np.tanh(W@h+x);f=np.r_[h,1.]
            if t>=LAG:
                g=q[t%LAG].copy();err=x-R@g
                loss.append(float(np.mean(err*err)));scale.append(float(np.mean(x*x)))
                if phase==0:R+=.2*np.outer(err,g)/max(1.,float(g@g))
            q[t%LAG]=f
        errors.append([np.mean(loss),np.mean(loss)/max(1e-12,np.mean(scale)),np.mean(loss[:200])])
    return np.array(errors)
def run(s,out):
    r=rng(s,10);w=norm(r.normal(0,1,(N,N)));np.fill_diagonal(w,0.);w=norm(w)
    stream=field(s,20,PRE);sequences=[(field(s,21,TRAIN),field(s,22,TEST)),(ar(s,23,TRAIN),ar(s,24,TEST))]
    near=(np.arange(N)[:,None]-np.arange(N)[None,:])%N
    adj=(near==1)|(near==N-1);far=(near>=N//4)&(near<=3*N//4)
    rows=[];weights=[];loss=[]
    for arm in ARMS:
        W=develop(w,stream,s,arm);q=np.array([probe(W,a,b) for a,b in sequences])
        weights.append(W);loss.append(q)
        rows.append(dict(seed=s,arm=arm,near=float(np.mean(abs(W[adj]))),far=float(np.mean(abs(W[far]))),displacement=float(np.linalg.norm(W-w)),structured_train=float(q[0,0,1]),structured_test=float(q[0,1,1]),independent_train=float(q[1,0,1]),independent_test=float(q[1,1,1])))
    p=pathlib.Path(out)/f"s{s}.npz";np.savez_compressed(p,initial=w,scaffold=stream,weights=np.array(weights),loss=np.array(loss),arms=np.array(ARMS))
    def corr(a,b):return float(np.corrcoef(a.ravel(),b.ravel())[0,1])
    return dict(seed=s,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),neighbor_corr=corr(stream,np.roll(stream,1,axis=1)),far_corr=corr(stream,np.roll(stream,N//2,axis=1)),lag1=corr(stream[:-1],stream[1:]),active=float(np.mean(stream>np.tanh(1))),rows=rows)
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",required=True,type=pathlib.Path);a=p.parse_args()
    a.out.mkdir(exist_ok=True);assert not list(a.out.glob("*.npz"))
    root=pathlib.Path(__file__).resolve().parents[1];start=time.time()
    commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip()
    with cf.ProcessPoolExecutor(max_workers=8) as ex:
        fs={ex.submit(run,s,str(a.out)):s for s in SEEDS};rows=[]
        for f in cf.as_completed(fs):
            q=f.result();rows.append(q);print(len(rows),"/8 seed",q["seed"],flush=True)
    rows.sort(key=lambda x:x["seed"]);out={}
    for arm in ARMS:
        qs=[r for q in rows for r in q["rows"] if r["arm"]==arm]
        out[arm]={k:float(np.mean([r[k] for r in qs])) for k in ("near","far","displacement","structured_train","structured_test","independent_train","independent_test")}
    result=dict(commit=commit,seconds=time.time()-start,rows=rows,arms=out,field={k:float(np.mean([r[k] for r in rows])) for k in ("neighbor_corr","far_corr","lag1","active")})
    (a.out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False))
    print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2),flush=True)
if __name__=="__main__":main()
