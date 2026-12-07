import sys,copy,time,json
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT/'embodied'),str(ROOT)]
from factorial_survival import ScarcityWorld
from productive_capital import CapitalEvidenceAgent
from survival_env import N
from diagnostics.d27 import benchmark as io
SEEDS=list(range(1300,1306));STEPS=1800;ARMS=['baseline','reset','bank']
class AliasWorld(ScarcityWorld):
 def __init__(self,seed,condition):
  super().__init__(seed,0);self.alias=0
  r=np.random.default_rng(seed+900000)
  self.switches=np.cumsum(r.integers(350,451,4)).tolist() if condition=='recurring' else []
 def observation(self):
  view,E,inv,damage=super().observation()
  if self.alias:
   p,m=self.ids['plant'],self.ids['material']
   view=np.where(view==p,m,np.where(view==m,p,view))
   inv=m if inv==p else p if inv==m else inv
  return view,E,inv,damage
class MemoryAgent(CapitalEvidenceAgent):
 def __init__(self,seed,arm):
  super().__init__(seed,'risk_capital');self.variant=arm;self.bank=[];self.changes=[]
 def snapshot(self):
  return (copy.deepcopy({k:v for k,v in self.model.items() if k[0]>=4}),
          {k:list(v[-64:]) for k,v in self.samples.items() if k[0]>=4},
          copy.deepcopy(dict(self.reward_samples)),set(self.capital_tiles),set(self.capital_edges))
 def restore(self,snap,o):
  self.model={k:v for k,v in self.model.items() if k[0]<4}
  self.samples=defaultdict(list);self.reward_samples=defaultdict(lambda:[0,0.])
  self.capital_tiles=set();self.capital_edges=set()
  if snap:
   m,s,r,c,e=copy.deepcopy(snap);self.model.update(m);self.samples.update(s);self.reward_samples.update(r);self.capital_tiles=c;self.capital_edges=e
  self.edges={};self.lock=None;self.active_chain=None;self.probe_target=None;self.clear_target=None
  self.first_graph=None;self.skill_health=defaultdict(lambda:[0,0]);self.map.fill(-1);self.observe(o)
 def learn(self,a,o,new,reward):
  k=self.key(a,int(self.map[self.dest(self.pos,a)]),o[2])
  f=self.model.get(k);out=(int(new[2]),int(new[0][2,2]))
  if self.variant!='baseline' and a>=4 and f and f.n>=3:
   pred,n=f.outcomes.most_common(1)[0]
   if n/f.n>=.9 and pred[0]!=out[0]:
    old=self.snapshot();matches=[]
    if self.variant=='bank':
     for i,snap in enumerate(self.bank):
      ef=snap[0].get(k)
      if ef and ef.n>=3:
       p,n=ef.outcomes.most_common(1)[0]
       if p[0]==out[0] and n/ef.n>=.9:matches.append((n/ef.n,min(ef.n,64),i))
    hit=bool(matches);snap=self.bank.pop(max(matches)[2]) if hit else None
    if self.variant=='bank':
     self.bank.append(old);self.bank=self.bank[-4:]
    self.restore(snap,o);self.changes.append((self.now,int(hit)))
  result=super().learn(a,o,new,reward)
  if self.variant!='baseline' and len(self.samples.get(k,[]))>64:self.samples[k]=self.samples[k][-64:]
  return result
def run(seed,condition,arm):
 w=AliasWorld(seed,condition);a=MemoryAgent(seed,arm);o=w.observation();a.observe(o,True)
 ev=Counter();rows=[];start=time.monotonic()
 for t in range(STEPS):
  if t in w.switches:w.alias=1-w.alias
  o=w.observation();i,j=a.pos;a.map[np.ix_((i+np.arange(-2,3))%N,(j+np.arange(-2,3))%N)]=o[0]
  act=a.action(o);new,r,dead,event=w.step(act);a.learn(act,o,new,r)
  ev[event]+=1
  rows.append(dict(seed=seed,condition=condition,arm=arm,t=t+1,phase=sum(x<=t for x in w.switches),energy=new[1],dead=int(dead),event=event,action=act,changes=len(a.changes),recalls=sum(x[1] for x in a.changes),material=int(np.sum(w.grid==w.ids['material']))))
  if dead:a.observe(w.reset_body(),True)
 return dict(seed=seed,condition=condition,arm=arm,steps=STEPS,deaths=sum(x['dead'] for x in rows),mean_energy=np.mean([x['energy'] for x in rows]),cooked=ev['cooked'],process=ev['process'],hazard=ev['hazard'],misuse=ev['misuse'],harvest=ev['harvest'],tool=ev['tool'],material=rows[-1]['material'],changes=len(a.changes),recalls=sum(x[1] for x in a.changes),switches=json.dumps(w.switches),detections=json.dumps(a.changes),seconds=time.monotonic()-start),rows
def main():
 condition=sys.argv[1];out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False);rs=[];ts=[]
 for seed in SEEDS:
  for arm in ARMS:
   r,t=run(seed,condition,arm);rs.append(r);ts+=t
   io.save(out,'runs',rs);io.save(out,'trace',ts)
   print(condition,seed,arm,r['deaths'],r['cooked'],r['changes'],r['recalls'],round(r['seconds'],2),flush=True)
 print('DONE',condition,len(rs),flush=True)
if __name__=='__main__':main()
