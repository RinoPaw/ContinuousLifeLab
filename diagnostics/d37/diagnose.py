"""Post-run paired trace audit of protection-triggered action divergences."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from diagnostics.d37.benchmark import ValueAgent,b
def trial(seed,arm):
 w=b.ScarcityWorld(seed,0);a=ValueAgent(seed,arm);o=w.observation();a.observe(o,True)
 rows=[]
 for t in range(400):
  old=a.stats['capital_veto'];act=a.action(o)
  key=a.key(act,int(a.map[a.dest(a.pos,act)]),o[2])
  new,r,dead,event=w.step(act);a.learn(act,o,new,r)
  rows.append(dict(t=t+1,action=act,key=key,event=event,energy=new[1],veto=int(a.stats['capital_veto']-old),protected=sorted(a.capital_tiles),values={str(k):[len(v),float(sum(v)/len(v))] for k,v in a.returns.items() if v}))
  if dead:a.pending.clear();new=w.reset_body();a.observe(new,True)
  o=new
 return w.ids,rows
def main():
 ids,n=trial(1600,'none');_,d=trial(1600,'delayed');_,i=trial(1600,'immediate')
 first=next(t for t,(x,y) in enumerate(zip(n,d)) if x['action']!=y['action'])
 print('Evaluator semantic IDs',ids,'first delayed divergence',first+1)
 print('none',json.dumps(n[max(0,first-2):first+3]))
 print('delayed',json.dumps(d[max(0,first-2):first+3]))
 print('delayed vetoes',json.dumps([x for x in d if x['veto']][:5]))
 print('immediate vetoes',json.dumps([x for x in i if x['veto']][:5]))
if __name__=='__main__':main()
