"""Learn anonymous local effects from observed transitions; map memory and short beam MPC.
Prior knowledge: compass movement, torus size, body energy and inventory observations.
No privileged world fields or item identities used by Agent.
"""
from collections import Counter,deque
import numpy as np, argparse,json,csv
from pathlib import Path
from survival_env import World,N,DIRS,selftest as envtest
MODES=('random','reactive','planner','progress')
class Effect:
    def __init__(self):self.n=0;self.mean=-1.;self.outcomes=Counter();self.err=deque(maxlen=32)
    def update(self,r,next_pair):
        self.err.append(abs(r-self.mean));self.n+=1;self.mean+=(r-self.mean)/self.n;self.outcomes[next_pair]+=1
    def lp(self):
        if len(self.err)<16:return 0.
        x=list(self.err);k=len(x)//2;return max(0.,np.mean(x[:k])-np.mean(x[k:]))
class Agent:
    def __init__(self,seed,mode):
        self.r=np.random.default_rng(seed+100000);self.mode=mode;self.model={};self.map=np.full((N,N),-1,int);self.visits=np.zeros((N,N),int);self.pos=(0,0);self.known=set();self.last=None
    def observe(self,o,reset=False):
        if reset:self.pos=(0,0)
        if self.mode=='reactive':self.map.fill(-1)
        i,j=self.pos;self.map[np.ix_((i+np.arange(-2,3))%N,(j+np.arange(-2,3))%N)]=o[0];self.visits[self.pos]+=1;self.known.update(map(tuple,np.argwhere(self.map!=-1)))
    def key(self,a,tile,inv):return (0,tile,0) if a<4 else (a,tile,inv)
    def dest(self,pos,a):return ((pos[0]+DIRS[a][0])%N,(pos[1]+DIRS[a][1])%N) if a<4 else pos
    def action(self,o):
        E=o[1];inv=o[2];self.last=o
        if self.mode=='random' or self.r.random()<(.15 if E>25 else .05):return int(self.r.integers(6))
        H=1 if self.mode=='reactive' else 4;beam=[(0.,self.pos,inv,E,{},(),frozenset())];best=None
        for h in range(H):
            cand=[]
            for score,pos,held,energy,edits,path,seen in beam:
                if energy<=0:cand.append((score,pos,held,energy,edits,path,seen));continue
                for a in range(6):
                    dst=self.dest(pos,a);tile=edits.get(dst,int(self.map[dst]));key=self.key(a,tile,held);f=self.model.get(key);count=f.n if f else 0;r=f.mean if f else -1.;newheld=held;newed=edits
                    if a>=4 and f and f.outcomes:
                        newheld,ntile=f.outcomes.most_common(1)[0][0];newed=dict(edits);newed[dst]=ntile
                    e2=min(100.,energy+r);gain=e2-energy;curiosity=(3. if E>70 else 1.2 if E>25 else .15);bonus=0.
                    if key not in seen:bonus=curiosity/np.sqrt(1+count)
                    if self.mode=='progress' and f and key not in seen:bonus+=curiosity*min(3.,f.lp())
                    if a<4 and dst!=pos:bonus+=curiosity*.7/np.sqrt(1+self.visits[dst])
                    # Body-state utility and curiosity.
                    utility=gain*(1.5 if energy<25 and gain<0 else 1.)+bonus-(100. if e2<=0 else 0.)
                    cand.append((score+(.95**h)*utility,dst,newheld,e2,newed,path+(a,),seen|{key}))
            cand.sort(key=lambda x:x[0],reverse=True);beam=cand[:8]
        return int(beam[0][5][0])
    def learn(self,a,o,new,reward):
        dst=self.dest(self.pos,a);tile=int(self.map[dst]);key=self.key(a,tile,o[2]);f=self.model.setdefault(key,Effect());unknown=f.n==0;f.update(reward,(new[2],int(new[0][2,2])));self.pos=dst;self.observe(new);return unknown

def run(seed,mode,steps):
    w=World(seed);b=Agent(seed,mode);o=w.observation();b.observe(o,True);events=Counter();deaths=0;energies=[];life=0;longest=0;first_process=None;first_cooked=None;unknown=Counter();bins=Counter();trace=[]
    for t in range(steps):
        level='high' if o[1]>70 else 'low' if o[1]<25 else 'mid';bins[level]+=1;a=b.action(o);new,r,dead,event=w.step(a);u=b.learn(a,o,new,r);unknown[level]+=int(u);events[event]+=1;life+=1;longest=max(longest,life);energies.append(new[1]);
        if event=='process' and first_process is None:first_process=t+1
        if event=='cooked' and first_cooked is None:first_cooked=t+1
        if t%20==0:trace.append(dict(t=t+1,energy=new[1],deaths=deaths,position=list(b.pos)))
        if dead:deaths+=1;life=0;new=w.reset_body();b.observe(new,True)
        o=new
    return dict(seed=seed,mode=mode,steps=steps,deaths=deaths,mean_energy=float(np.mean(energies)),longest_life=longest,food=events['food'],raw=events['raw'],cooked=events['cooked'],process=events['process'],hazard=events['hazard'],misuse=events['misuse'],clear=events['clear'],map_coverage=len(b.known),learned_effects=len(b.model),first_process=first_process,first_cooked=first_cooked,unknown_high=unknown['high']/max(1,bins['high']),unknown_low=unknown['low']/max(1,bins['low']),high_steps=bins['high'],low_steps=bins['low'],trace=trace)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--selftest',action='store_true');p.add_argument('--steps',type=int,default=1200);p.add_argument('--out',default='survival_report');a=p.parse_args();envtest()
    if not a.selftest:
        out=Path(a.out);out.mkdir(exist_ok=True);rows=[]
        for seed in range(3,8):
            for mode in MODES:
                q=run(seed,mode,a.steps);rows.append(q);(out/f'{mode}_s{seed}.json').write_text(json.dumps(q,indent=2));print({k:v for k,v in q.items() if k!='trace'},flush=True)
        flat=[{k:v for k,v in r.items() if k!='trace'} for r in rows]
        with (out/'runs.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=flat[0]);w.writeheader();w.writerows(flat)
        summary=[dict(mode=m,**{k:float(np.mean([r[k] for r in flat if r['mode']==m])) for k in ('deaths','mean_energy','longest_life','food','raw','cooked','process','hazard','misuse','clear','map_coverage','unknown_high','unknown_low')}) for m in MODES];(out/'summary.json').write_text(json.dumps(summary,indent=2));print(summary)
