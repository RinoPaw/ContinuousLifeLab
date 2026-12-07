"""D36: bounded composition of learned interaction effects."""
import sys,time,json,math
from pathlib import Path
from collections import Counter
import numpy as np
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT/'embodied'),str(ROOT)]
from factorial_survival import ScarcityWorld
from productive_capital import CapitalEvidenceAgent
from diagnostics.d27 import benchmark as io
SEEDS=list(range(1500,1506));STEPS=1200;CAP=64;MAXLEN=4
ARMS=('original','atomic','compose','compose_no_capital')
class SkillAgent(CapitalEvidenceAgent):
 def __init__(self,seed,arm):
  super().__init__(seed,'risk_capital')
  self.variant=arm;self.library=set();self.stamp=None;self.birth=0;self.pruned=0;self.proposals=0;self.peak=0
  self.selected=Counter();self.completed=Counter()
  self.started_len=0
  if arm=='compose_no_capital':self.protect=False
 def update_library(self):
  edges={k:v for k,v in self.edges.items() if v[3]>=.8 and (v[0]!=k[2] or v[1]!=k[1] or v[2]>0)}
  stamp=(self.now,tuple(sorted((k,v[0],v[1],v[2]>0) for k,v in edges.items())))
  if stamp==self.stamp:return
  self.stamp=stamp
  def valid(c):
   return all(k in edges for k in c) and all(edges[a][0]==b[2] for a,b in zip(c,c[1:]))
  atoms={(k,) for k in edges}
  pool={c for c in self.library if valid(c)}|atoms
  if self.variant!='atomic':
   ext=set()
   for c in sorted(pool):
    if len(c)>=MAXLEN or any(edges[x][0]==c[0][2] for x in c):continue
    for k in sorted(edges):
     if k[2]==edges[c[-1]][0] and k not in c:
      ext.add(c+(k,));self.proposals+=1
   pool|=ext
  else:pool=atoms
  def rank(c):
   gain=sum(edges[k][2] for k in c);rel=math.prod(edges[k][3] for k in c)
   return (gain/len(c)*rel,rel,-len(c),c)
  selected=set(sorted(atoms,key=rank,reverse=True)[:CAP])
  selected.update(sorted(pool-atoms,key=rank,reverse=True)[:max(0,CAP-len(selected))])
  self.birth+=len(selected-self.library);self.pruned+=len(self.library-selected)
  self.library=selected;self.peak=max(self.peak,len(selected))
 def chains(self,inv):
  if self.variant=='original':return super().chains(inv)
  self.update_library()
  return sorted(c for c in self.library if c[0][2]==inv and self.edges[c[-1]][2]>0 and sum(self.edges[k][2] for k in c)>0)
 def choose_lock(self,chain,path,kind):
  self.selected[len(chain)]+=1;self.started_len=len(chain)
  return super().choose_lock(chain,path,kind)
 def learn(self,a,o,new,reward):
  before=self.stats['option_completed']
  result=super().learn(a,o,new,reward)
  if self.stats['option_completed']>before:self.completed[self.started_len]+=1
  return result
def run(seed,pressure,arm):
 w=ScarcityWorld(seed,pressure);a=SkillAgent(seed,arm);o=w.observation();a.observe(o,True)
 ev=Counter();rows=[];start=time.monotonic();life=longest=0
 first_process=first_cooked=-1
 for t in range(STEPS):
  act=a.action(o);new,r,dead,event=w.step(act);a.learn(act,o,new,r)
  ev[event]+=1;life+=1;longest=max(life,longest)
  if event=='process' and first_process<0:first_process=t+1
  if event=='cooked' and first_cooked<0:first_cooked=t+1
  rows.append(dict(seed=seed,pressure=pressure,arm=arm,t=t+1,energy=new[1],dead=int(dead),event=event,action=act,library=len(a.library),births=a.birth,pruned=a.pruned,proposals=a.proposals,completed=a.stats['option_completed'],material=int(np.sum(w.grid==w.ids['material']))))
  if dead:life=0;new=w.reset_body();a.observe(new,True)
  o=new
 result=dict(seed=seed,pressure=pressure,arm=arm,steps=STEPS,deaths=sum(x['dead'] for x in rows),mean_energy=np.mean([x['energy'] for x in rows]),longest_life=longest,food=ev['food'],cooked=ev['cooked'],process=ev['process'],hazard=ev['hazard'],misuse=ev['misuse'],material=rows[-1]['material'],first_process=first_process,first_cooked=first_cooked,library=len(a.library),peak=a.peak,births=a.birth,pruned=a.pruned,proposals=a.proposals,selected=json.dumps(dict(a.selected)),completed=json.dumps(dict(a.completed)),option_completed=a.stats['option_completed'],capital_veto=a.stats['capital_veto'],seconds=time.monotonic()-start)
 return result,rows
def main():
 pressure=int(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False);rs=[];ts=[]
 for seed in SEEDS:
  for arm in ARMS:
   r,t=run(seed,pressure,arm);rs.append(r);ts+=t
   io.save(out,'runs',rs);io.save(out,'trace',ts)
   print(pressure,seed,arm,r['deaths'],r['cooked'],r['food'],r['completed'],r['library'],r['material'],flush=True)
 print('DONE',pressure,len(rs),flush=True)
if __name__=='__main__':main()
