"""Read-only evaluator replay of fourth-round full arm, 10% seed 5.
Inspecting evaluator-only world IDs does not alter policy inputs or decisions.
"""
import json
from pathlib import Path
from collections import Counter
import numpy as np
from factorial_survival import ScarcityWorld
from homeostatic_discovery import LifeAgent

def main():
    w=ScarcityWorld(5,10)
    b=LifeAgent(5,7)
    o=w.observation()
    b.observe(o,True)
    plant=w.ids['plant']
    raw=w.ids['raw']
    material=w.ids['material']
    cooked=w.ids['cooked']
    keys=((5,plant,0),(5,material,raw))
    rows=[]
    deaths=[]
    last_cooked=None
    events=Counter()
    for t in range(1,4801):
        a=b.action(o)
        if 2150<=t<=2290:
            edges=[]
            for key in keys:
                f=b.model.get(key)
                ev=b.edges.get(key)
                samples=b.samples.get(key,[])
                edges.append(dict(key=key,n=f.n if f else 0,
                                  consistency=f.outcomes.most_common(1)[0][1]/f.n if f and f.n else None,
                                  reward_n=len(samples),edge=list(ev) if ev else None))
            terminals=[dict(key=k,edge=list(v)) for k,v in b.edges.items() if k[2]==cooked and v[0]==0]
            chains=[c for c in b.chains(0) if any(k==keys[0] for k in c) and any(k==keys[1] for k in c)]
            # No additional planner calls: instrument only observed state and retained evidence.
            rows.append(dict(t=t,energy=float(o[1]),inventory=int(o[2]),
                             plant_map=int(np.sum(b.map==plant)),material_map=int(np.sum(b.map==material)),
                             plant_visible=int(np.sum(o[0]==plant)),actual_plant=int(np.sum(w.grid==plant)),
                             cooling=int(np.sum(w.timer>0)),
                             known_chains=len(chains),edges=edges,terminal_edges=terminals,
                             lock=b.lock,kind=b.last_kind,action=a))
        new,r,dead,event=w.step(a)
        b.learn(a,o,new,r)
        events[event]+=1
        if event=='cooked':
            last_cooked=t
        if 2150<=t<=2290:
            rows[-1].update(event=event,new_energy=float(new[1]),new_inventory=int(new[2]),
                            plant_map_after=int(np.sum(b.map==plant)))
        if dead:
            deaths.append(t)
            new=w.reset_body()
            b.observe(new,True)
        o=new
    assert last_cooked==2170 and len(deaths)==18 and deaths[0]==2270,(last_cooked,deaths)
    out=Path('snapshot')
    out.mkdir(exist_ok=True)
    result=dict(seed=5,percent=10,ids=w.ids,death_ticks=deaths,last_cooked=last_cooked,rows=rows)
    (out/'seed5_snapshot.json').write_text(json.dumps(result,indent=2,allow_nan=False))
    for x in rows:
        print(json.dumps(x),flush=True)
if __name__=='__main__':
    main()
