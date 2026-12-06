import numpy as np
import argparse,csv,json,time
from pathlib import Path
from dataclasses import dataclass,asdict,replace
from collections import deque
@dataclass(frozen=True)
class C:
    steps:int=30000
    switch:int=12000
    delay:int=6
    target:float=.7
    decay:float=.015
    cost:float=.002
    nutri:float=.15
    safe:float=.02
    toxin:float=-.35
    weak:int=10
    reset:float=.25
    n:int=32
    gamma:float=.92
    lam:float=.85
    sigma:float=.05
    eps:float=.1
    lr:float=.001
    actor:float=.003
    critic:float=.01
    window:int=10
    seed:int=0
    method:str="bp"
def streams(seed):
    return [np.random.default_rng(s) for s in np.random.SeedSequence(seed).spawn(4)]
def obs(m,c,H,prev):
    x=np.zeros(12)
    for j in range(2):
        x[4*j+m[j]]=1
        x[4*j+3]=c[j]
    x[8]=H;x[9+prev]=1
    return x
class Env:
    def __init__(self,c):
        self.c=c; r=streams(c.seed)[0]
        self.m=r.integers(0,3,(c.steps+1,2))
        p=np.where(self.m==2,.9,.1);p[c.switch:]=.5
        self.q=(r.random(p.shape)<p).astype(int)
        self.t=0;self.H=c.target;self.prev=2;self.weak=0;self.dead=0;self.due={}
    def x(self): return obs(self.m[self.t],self.q[self.t],self.H,self.prev)
    def step(self,a):
        c=self.c;t=self.t;effect=self.due.pop(t,0.);m=q=-1
        forced=self.weak>0
        if forced:
            assert a==2
            self.H=0.;r=-c.target**2;self.weak-=1
            if self.weak==0:self.H=c.reset
        else:
            imm=0.
            if a<2:
                m=int(self.m[t,a]);q=int(self.q[t,a]);imm=(c.nutri,c.safe,0)[m]
                if m==2:self.due[t+c.delay]=self.due.get(t+c.delay,0.)+c.toxin
            self.H=float(np.clip(self.H+imm+effect-c.decay-c.cost*(a<2),0,1))
            r=-(self.H-c.target)**2
            if self.H==0:self.weak=c.weak;self.dead+=1
        self.prev=a;self.t+=1
        return r,m,q,effect,forced
def softmax(z):
    e=np.exp(z-z.max());return e/e.sum()
def score(pi,a,eps):
    d=-pi.copy();d[a]+=1
    return d*((1-eps)*pi[a]/((1-eps)*pi[a]+eps/3))
def clip(g):
    norm=np.sqrt(sum(np.sum(v*v) for v in g.values()))
    return {k:v/max(1.,norm) for k,v in g.items()}
class Agent:
    def __init__(self,c):
        self.c=c;_,r,self.ar,self.nr=streams(c.seed);n=c.n
        self.p=dict(X=r.normal(0,.25,(n,12)),R=r.normal(0,.5/np.sqrt(n),(n,n)),b=np.zeros(n),A=r.normal(0,.1,(3,n)),a=np.zeros(3),V=np.zeros(n),v=np.zeros(()))
        self.h=np.zeros(n);self.hist=deque(maxlen=c.window)
        self.er={k:np.zeros_like(self.p[k]) for k in ('X','R','b')}
        self.ea={k:np.zeros_like(self.p[k]) for k in ('A','a')}
    def f(self,x,h,z=0.):
        p=self.p;return np.tanh(p['X']@x+p['R']@h+p['b']+z)
    def pi(self,h):return softmax(self.p['A']@h+self.p['a'])
    def v(self,h):return float(self.p['V']@h+self.p['v'])
    def replay(self):
        h=self.hist[0][1].copy();rec=[]
        for x,_,z in self.hist:
            old=h;h=self.f(x,h,z);rec.append((x,old,h))
        return h,rec
    def bp(self,a):
        p=self.p;h,rec=self.replay()
        d=p['A'].T@score(self.pi(h),a,self.c.eps)
        g={k:np.zeros_like(p[k]) for k in self.er}
        for x,old,h in reversed(rec):
            dz=d*(1-h*h)
            g['X']+=np.outer(dz,x);g['R']+=np.outer(dz,old);g['b']+=dz
            d=p['R'].T@dz
        return g
    def decide(self,x,forced):
        c=self.c;old=self.h;bar=self.f(x,old)
        z=self.nr.normal(0,c.sigma,c.n) if c.method in ('np','bp_noise') and not forced else np.zeros(c.n)
        h=self.f(x,old,z);self.hist.append((x.copy(),old.copy(),z))
        pi=self.pi(h);mu=(1-c.eps)*pi+c.eps/3
        a=2 if forced else int(self.ar.choice(3,p=mu))
        d=np.zeros(3) if forced else score(pi,a,c.eps)
        ga={'A':np.outer(d,h),'a':d}
        if c.method=='np':
            s=z/c.sigma**2;gr={'X':np.outer(s,x),'R':np.outer(s,old),'b':s}
        elif c.method in ('bp','bp_noise') and not forced:gr=self.bp(a)
        else:gr={k:np.zeros_like(v) for k,v in self.er.items()}
        self.h=h
        return a,bar,ga,gr
    def update(self,bar,ga,gr,r,x):
        c=self.c;p=self.p
        if c.method in ('random','frozen'):return 0.
        td=r+c.gamma*self.v(self.f(x,self.h))-self.v(bar)
        for e,g,lr in ((self.ea,ga,c.actor),(self.er,gr,c.lr)):
            for k in e:e[k]*=c.gamma*c.lam;e[k]+=g[k]
            for k,v in clip({k:td*v for k,v in e.items()}).items():p[k]+=lr*v
        for k,v in clip({'V':td*bar,'v':np.asarray(td)}).items():p[k]+=c.critic*v
        return td
    def probe(self):
        h=self.h.copy()
        for _ in range(24):h=self.f(obs([1,1],[0,0],.7,2),h)
        out={}
        for H in (.35,.55,.7):
            p=np.zeros((3,2))
            for m in range(3):
                for q in range(2):
                    for j in range(2):
                        ms=[1,1];qs=[0,0];ms[j]=m;qs[j]=q
                        p[m,q]+=self.pi(self.f(obs(ms,qs,H,2),h))[j]/2
            for m,name in enumerate(('nutri','safe','toxin')):
                for q in range(2):out[f'H{H}_{name}_{q}']=float(p[m,q])
                out[f'H{H}_{name}_bias']=float(p[m,1]-p[m,0])
            out[f'H{H}_discrim']=float(p[1,0]-p[2,0])
            out[f'H{H}_nutri']=float(p[0].mean())
        return out
def save(path,rows):
    with open(path,'w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def run(c,root):
    out=root/f'{c.method}_L{c.window}_eps{c.eps}_s{c.seed}'
    out.mkdir(parents=True,exist_ok=False)
    (out/'config.json').write_text(json.dumps(asdict(c),indent=2),encoding='utf-8')
    e=Env(c);a=Agent(c);start=time.perf_counter();counter=clean=0
    rows=[];probes=[dict(step=0,counter=0,clean=0,**a.probe())]
    for t in range(c.steps):
        act,bar,ga,gr=a.decide(e.x(),e.weak>0);before=e.H
        v_pre=a.v(bar); pi_pre=a.pi(a.h)
        r,m,q,eff,forced=e.step(act);td=a.update(bar,ga,gr,r,e.x())
        if t>=c.switch and m==1 and q==1:counter+=1;clean+=int(eff==0)
        rows.append(dict(step=t,H_before=before,H=e.H,action=act,material=m,cue=q,delayed=eff,forced=int(forced),reward=r,td=td,value=v_pre,p0=float(pi_pre[0]),p1=float(pi_pre[1]),pwait=float(pi_pre[2]),exhaust=e.dead,counter=counter,clean=clean))
        if (t+1)%500==0 or t+1 in (c.switch,c.steps):
            probes.append(dict(step=t+1,counter=counter,clean=clean,**a.probe()))
            assert all(np.all(np.isfinite(v)) for v in a.p.values())
    save(out/'steps.csv',rows);save(out/'probes.csv',probes)
    np.savez_compressed(out/'weights.npz',**a.p,h=a.h)
    losses=np.array([-r['reward'] for r in rows])
    res=dict(method=c.method,window=c.window,eps=c.eps,seed=c.seed,loss=float(losses.mean()),phase1=float(losses[:c.switch].mean()),phase2=float(losses[c.switch:].mean()),exhaust=e.dead,seconds=time.perf_counter()-start,**probes[-1])
    (out/'summary.json').write_text(json.dumps(res,indent=2),encoding='utf-8')
    print(json.dumps({k:res[k] for k in ('method','window','eps','seed','loss','exhaust','counter','seconds')}),flush=True)
    return res
def selftest():
    c=C(steps=100,switch=40,n=5)
    e=Env(c);e.m[:]=1;e.m[0,0]=2
    assert e.step(0)[3]==0
    for _ in range(5):assert e.step(2)[3]==0
    assert e.step(2)[3]==-.35
    e=Env(c);e.H=.001;e.step(2);assert e.weak==10
    for _ in range(10):assert abs(e.step(2)[0]+.49)<1e-12
    assert e.H==.25 and e.dead==1
    a=Agent(c);b=Agent(replace(c,method='np'))
    assert all(np.array_equal(a.p[k],b.p[k]) for k in a.p)
    assert np.array_equal(Env(c).q,Env(replace(c,method='np')).q)
    rng=np.random.default_rng(7)
    for _ in range(4):a.decide(rng.normal(size=12),False)
    g=a.bp(0)
    def obj():
        h,_=a.replay();return np.log(.9*a.pi(h)[0]+.1/3)
    eps=1e-5
    for k in g:
        ix=(0,)*g[k].ndim;old=a.p[k][ix]
        a.p[k][ix]=old+eps;hi=obj();a.p[k][ix]=old-eps;lo=obj();a.p[k][ix]=old
        assert np.isclose((hi-lo)/(2*eps),g[k][ix],atol=1e-7),k
    z=rng.normal(0,.05,500000);y=np.tanh(.3+z)
    assert abs(np.mean((y-np.tanh(.3))*z/.05**2)-np.mean(1-y*y))<.02
    p={k:v.copy() for k,v in a.p.items()};h=a.h.copy();a.probe()
    assert all(np.array_equal(p[k],a.p[k]) for k in p) and np.array_equal(h,a.h)
    print('PASS: delayed effect, exhaustion, paired RNG/init, BPTT finite differences, Gaussian score, isolated probe')
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--selftest',action='store_true')
    ap.add_argument('--steps',type=int,default=30000)
    ap.add_argument('--seeds',type=int,default=10)
    ap.add_argument('--seed-start',type=int,default=0)
    ap.add_argument('--methods',default='bp4,bp10,np,random,frozen')
    ap.add_argument('--eps',default='.1,0')
    ap.add_argument('--lr',type=float,default=.001)
    ap.add_argument('--actor',type=float,default=.003)
    ap.add_argument('--critic',type=float,default=.01)
    ap.add_argument('--out',default='results')
    ap.add_argument('--profile',choices=['original','calibrated'],default='original')
    a=ap.parse_args()
    if a.selftest:selftest();return
    methods={'bp4':('bp',4),'bp10':('bp',10),'np':('np',10),'bp_noise':('bp_noise',10),'random':('random',10),'frozen':('frozen',10),'head':('head',10)}
    tags=a.methods.split(',')
    invalid=[tag for tag in tags if tag not in methods]
    if invalid:ap.error(f"unknown --methods value(s): {', '.join(map(repr,invalid))}; choose from {', '.join(methods)}")
    if len(tags)!=len(set(tags)):ap.error('--methods must not contain duplicates')
    if a.steps<10:ap.error('--steps must be at least 10')
    if a.seeds<1:ap.error('--seeds must be at least 1')
    epsilons=[]
    if any(tag!='random' for tag in tags):
        try:epsilons=[float(v) for v in a.eps.split(',')]
        except ValueError:ap.error('--eps must be a comma-separated list of numbers in [0, 1]')
        if any(not 0<=eps<=1 for eps in epsilons):ap.error('--eps values must be in [0, 1]')
        if len(epsilons)!=len(set(epsilons)):ap.error('--eps must not contain duplicates')
    root=Path(a.out)
    try:root.mkdir(parents=True,exist_ok=False)
    except FileExistsError:ap.error(f'output path already exists: {root}; choose a new --out path')
    rows=[]
    phys={} if a.profile=='original' else dict(nutri=.075,safe=.01,toxin=-.0475,decay=.0075,cost=.001)
    for seed in range(a.seed_start,a.seed_start+a.seeds):
        for tag in tags:
            method,w=methods[tag]
            for eps in ([1.] if tag=='random' else epsilons):
                rows.append(run(C(steps=a.steps,switch=int(a.steps*.4),seed=seed,method=method,window=w,eps=eps,lr=0. if tag=='head' else a.lr,actor=a.actor,critic=a.critic,**phys),root))
                save(root/'summary.csv',rows)
    try:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        groups={}
        for f in root.glob('*/probes.csv'):
            with open(f,newline='',encoding='utf-8') as fp:r=list(csv.DictReader(fp))
            groups.setdefault(f.parent.name.rsplit('_s',1)[0],[]).append(r)
        fig,axs=plt.subplots(2,2,figsize=(12,8),layout='constrained')
        for ax,k in zip(axs.flat,('H0.55_safe_bias','H0.55_discrim','H0.55_nutri','counter')):
            for name,runs in sorted(groups.items()):
                x=[int(r['step']) for r in runs[0]];y=np.array([[float(r[k]) for r in run] for run in runs])
                mean=y.mean(0);sd=y.std(0)
                ax.plot(x,mean,label=name);ax.fill_between(x,mean-sd,mean+sd,alpha=.12)
            ax.axvline(a.steps*.4,color='gray',ls='--');ax.set_title(k);ax.set_xlabel('step')
        axs[0,0].legend(fontsize=7);fig.savefig(root/'probes.png',dpi=140);plt.close(fig)
    except ImportError:print('Matplotlib missing; raw CSV saved')
if __name__=='__main__':main()
