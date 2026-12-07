import sys,copy,json,time
from pathlib import Path
from collections import deque,Counter
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from diagnostics.d34 import benchmark as d34
from survival_agent import Effect
SEEDS=list(range(1400,1406));STEPS=1800
class ContextAgent(d34.MemoryAgent):
 def __init__(self,seed,arm):
  super().__init__(seed,'reset' if arm=='multi' else arm)
  self.arm35=arm;self.history=deque(maxlen=16);self.pending=False
  self.archive=[];self.retrievals=[];self.audit=[];self.origin=0;self.examined=0
 def restore(self,snap,o):
  if self.arm35=='multi' and snap is None:
   self.archive.append((self.origin,self.snapshot()))
   self.archive=self.archive[-4:];self.origin=self.now
   self.history.clear();self.pending=True
  return super().restore(snap,o)
 def assess(self,snap):
  hits=set();good=bad=unknown=0
  for key,out,r,uncensored in self.history:
   f=snap[0].get(key)
   if not f or f.n<2:unknown+=1;continue
   pred,n=f.outcomes.most_common(1)[0]
   if n/f.n<.8:unknown+=1;continue
   if pred==out:hits.add(key);good+=1
   else:bad+=1
  novel=sum(k not in self.model or self.model[k].n<2 for k in snap[0])
  return good,bad,len(hits),unknown,novel
 def learn(self,a,o,new,reward):
  key=self.key(a,int(self.map[self.dest(self.pos,a)]),o[2])
  out=(int(new[2]),int(new[0][2,2]))
  result=super().learn(a,o,new,reward)
  if self.arm35!='multi' or not self.pending or a<4:return result
  self.history.append((key,out,float(reward),0<new[1]<100))
  scored=[]
  for i,(origin,snap) in enumerate(self.archive):
   good,bad,distinct,unknown,novel=self.assess(snap);self.examined+=1
   self.audit.append((self.now,origin,good,bad,distinct,unknown,novel))
   if good>=3 and distinct>=2 and bad==0 and novel>0:scored.append((distinct,good,novel,-unknown,i))
  if scored:
   i=max(scored)[-1];origin,snap=self.archive.pop(i)
   # Preserve fresh map and movement; replay only new interaction evidence.
   visible=self.map.copy();visits=self.visits.copy()
   d34.MemoryAgent.restore(self,snap,new)
   self.map=visible;self.visits=visits
   for k,p,r,unc in self.history:
    self.model.setdefault(k,Effect()).update(r,p)
    if unc:
     self.samples[k].append(r);self.samples[k]=self.samples[k][-64:]
     self.reward_samples[k][0]+=1;self.reward_samples[k][1]+=r
   self.origin=origin;self.pending=False
   self.retrievals.append((self.now,origin))
   self.history.clear()
  return result
def run(seed,condition,arm):
 w=d34.AliasWorld(seed,condition);a=ContextAgent(seed,arm);o=w.observation();a.observe(o,True)
 ev=Counter();rows=[];start=time.monotonic()
 for t in range(STEPS):
  if t in w.switches:w.alias=1-w.alias
  o=w.observation();i,j=a.pos;N=d34.N
  a.map[np.ix_((i+np.arange(-2,3))%N,(j+np.arange(-2,3))%N)]=o[0]
  act=a.action(o);new,r,dead,event=w.step(act);a.learn(act,o,new,r)
  ev[event]+=1
  rows.append(dict(seed=seed,condition=condition,arm=arm,t=t+1,phase=sum(x<=t for x in w.switches),energy=new[1],dead=int(dead),event=event,changes=len(a.changes),recalls=len(a.retrievals)+sum(x[1] for x in a.changes),material=int(np.sum(w.grid==w.ids['material']))))
  if dead:a.observe(w.reset_body(),True)
 ret=a.retrievals;correct=sum(sum(x<t for x in w.switches)%2==sum(x<origin for x in w.switches)%2 for t,origin in ret)
 record=dict(seed=seed,condition=condition,arm=arm,steps=STEPS,deaths=sum(x['dead'] for x in rows),mean_energy=np.mean([x['energy'] for x in rows]),cooked=ev['cooked'],process=ev['process'],hazard=ev['hazard'],misuse=ev['misuse'],material=rows[-1]['material'],changes=len(a.changes),recalls=len(ret)+sum(x[1] for x in a.changes),correct_multi_recalls=correct,examined=a.examined,switches=json.dumps(w.switches),detections=json.dumps(a.changes),retrievals=json.dumps(ret),seconds=time.monotonic()-start)
 audit=[dict(seed=seed,condition=condition,arm=arm,t=t,origin=origin,good=good,bad=bad,distinct=distinct,unknown=unknown,novel=novel) for t,origin,good,bad,distinct,unknown,novel in a.audit]
 return record,rows,audit
def main():
 condition=sys.argv[1];out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False)
 rs=[];ts=[];aa=[]
 for seed in SEEDS:
  for arm in ('reset','bank','multi'):
   r,t,a=run(seed,condition,arm);rs.append(r);ts+=t;aa+=a
   d34.io.save(out,'runs',rs);d34.io.save(out,'trace',ts)
   if aa:d34.io.save(out,'audit',aa)
   print(condition,seed,arm,r['deaths'],r['cooked'],r['changes'],r['recalls'],r['correct_multi_recalls'],r['examined'],flush=True)
 print('DONE',condition,len(rs),flush=True)
if __name__=='__main__':main()
