"""Experiential delayed value vs prior resource safeguard."""
import sys,math,json,time
from pathlib import Path
from collections import Counter,defaultdict,deque
import numpy as np
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from diagnostics.d36 import benchmark as b
SEEDS=list(range(1600,1606));STEPS=1200;H=16;GAMMA=.98
ARMS=('hand','none','immediate','delayed')
class ValueAgent(b.SkillAgent):
 def __init__(self,seed,arm):
  super().__init__(seed,'compose' if arm=='hand' else 'compose_no_capital')
  self.value_arm=arm;self.pending=[];self.returns=defaultdict(lambda:deque(maxlen=64));self.protected=set();self.credits=0;self.vetoes=0;self.peak_protected=0
 def destroys_capital(self,key):
  if self.value_arm=='hand':return super().destroys_capital(key)
  if self.value_arm=='none' or key[0]<4 or key[1] not in self.protected:return False
  f=self.model.get(key)
  if not f or not f.outcomes:return True
  (_,nt),n=f.outcomes.most_common(1)[0]
  return nt!=key[1] or n/f.n<.75
 def learn(self,a,o,new,reward):
  key=self.key(a,int(self.map[self.dest(self.pos,a)]),o[2]);tile=key[1]
  reusable=a>=4 and int(new[0][2,2])==tile and new[2]!=o[2]
  dead=new[1]<=0
  if self.value_arm in ('immediate','delayed'):
   keep=[]
   for k,age,total,initial in self.pending:
    age+=1;total+=GAMMA**age*reward
    if age>=H-1 or dead:
     self.returns[k].append(initial if self.value_arm=='immediate' else total);self.credits+=1
    else:keep.append((k,age,total,initial))
   self.pending=keep
   if reusable and not dead:self.pending.append((key,0,float(reward),float(reward)))
   self.protected={k[1] for k,v in self.returns.items() if len(v)>=2 and np.mean(v)>0}
   self.capital_tiles=set(self.protected)
   self.peak_protected=max(self.peak_protected,len(self.protected))
  return super().learn(a,o,new,reward)
def run(seed,pressure,arm):
 w=b.ScarcityWorld(seed,pressure);a=ValueAgent(seed,arm);o=w.observation();a.observe(o,True)
 ev=Counter();rows=[];start=time.monotonic()
 for t in range(STEPS):
  act=a.action(o);new,r,dead,event=w.step(act);a.learn(act,o,new,r);ev[event]+=1
  p=a.capital_tiles
  rows.append(dict(seed=seed,pressure=pressure,arm=arm,t=t+1,energy=new[1],dead=int(dead),event=event,action=act,credits=a.credits,protected=len(p),protect_material=int(w.ids['material'] in p),material=int(np.sum(w.grid==w.ids['material']))))
  if dead:
   a.pending.clear();new=w.reset_body();a.observe(new,True)
  o=new
 vals={str(k):[len(v),float(np.mean(v))] for k,v in a.returns.items() if v}
 result=dict(seed=seed,pressure=pressure,arm=arm,steps=STEPS,deaths=sum(x['dead'] for x in rows),mean_energy=np.mean([x['energy'] for x in rows]),food=ev['food'],cooked=ev['cooked'],process=ev['process'],hazard=ev['hazard'],misuse=ev['misuse'],material=rows[-1]['material'],credits=a.credits,protected=rows[-1]['protected'],protect_material=rows[-1]['protect_material'],protect_material_ticks=sum(x['protect_material'] for x in rows),capital_veto=a.stats['capital_veto'],option_completed=a.stats['option_completed'],values=json.dumps(vals),seconds=time.monotonic()-start)
 return result,rows
def main():
 pressure=int(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False)
 rs=[];ts=[]
 for seed in SEEDS:
  for arm in ARMS:
   r,t=run(seed,pressure,arm);rs.append(r);ts+=t
   b.io.save(out,'runs',rs);b.io.save(out,'trace',ts)
   print(pressure,seed,arm,r['deaths'],r['cooked'],r['material'],r['credits'],r['protect_material_ticks'],flush=True)
 print('DONE',pressure,len(rs),flush=True)
if __name__=='__main__':main()
