"""Fifth-round evaluator; paired seeds, unchanged world dynamics."""
import argparse
import json
from collections import Counter
from pathlib import Path

import numpy as np
from survival_env import N, DIRS
from factorial_survival import ScarcityWorld
from homeostatic_discovery import LifeAgent, run as fourth_run
from option_diagnostics import ledger, window_report
from productive_capital import ARMS, make_agent, selftest as capital_test
from evidential_model import selftest as evidence_test


def report(rows):
    r=window_report(rows)
    if r is not None:
        r['spill_fraction']=r['cap_spill']/max(1,r['positive_gross'])
        r['hazard_loss_per_1000']=1000*r['hazard_loss']/r['steps']
    return r


def run(seed,arm,percent,steps,trace=False):
    w=ScarcityWorld(seed,percent)
    b=make_agent(seed,arm)
    o=w.observation()
    b.observe(o,True)
    rows=[]
    tr=[]
    events=Counter()
    energy=[]
    deaths=[]
    life=longest=0
    first_process=first_cooked=None
    last_cooked=None
    cycles=[]
    graph_at=None
    hazard_cells=Counter()
    capital_loss=[]
    tool_ticks=[]
    productive_map_min=None
    production_gap=0
    max_gap_after_graph=0
    last_success=None
    max_occupied=0
    occupied=0
    for t in range(1,steps+1):
        oldinv=o[2]
        pos=tuple(b.pos)
        a=b.action(o)
        graph_at=b.first_graph
        new,r,dead,event=w.step(a)
        if event=='tool':
            tool_ticks.append(t)
        if event=='tool' and graph_at is not None:
            capital_loss.append(dict(t=t,known_material=int(np.sum(b.map==w.ids['material'])),actual_material=int(np.sum(w.grid==w.ids['material']))))
        if graph_at is not None:
            m=int(np.sum(b.map==w.ids['material']))
            productive_map_min=m if productive_map_min is None else min(productive_map_min,m)
        b.learn(a,o,new,r)
        row=ledger(o[1],new[1],event,dead)
        row['positive_gross']=max(0,row['gross'])
        row['option_action']=int(b.last_kind.startswith('option'))
        row['material_held']=int(oldinv==w.ids['material'])
        row['productive_held']=int(oldinv==w.ids['cooked'])
        rows.append(row)
        events[event]+=1
        energy.append(new[1])
        life+=1
        longest=max(longest,life)
        if oldinv!=0:
            occupied+=1
            max_occupied=max(max_occupied,occupied)
        if new[2]==0 or new[2]!=oldinv:
            occupied=0
        if event=='process' and first_process is None:
            first_process=t
        if graph_at is not None:
            production_gap+=1
            max_gap_after_graph=max(max_gap_after_graph,production_gap)
        if event=='cooked':
            if first_cooked is None:
                first_cooked=t
            if last_cooked is not None:
                cycles.append(t-last_cooked)
            last_cooked=t
            last_success=t
            production_gap=0
        if event=='hazard':
            hazard_cells[tuple(b.pos)]+=1
        if trace:
            tr.append(dict(t=t,pos=list(pos),next_pos=list(b.pos),inv=int(oldinv),
                           next_inv=int(new[2]),energy=float(o[1]),next_energy=float(new[1]),
                           a=a,event=event,kind=b.last_kind,dead=bool(dead),
                           graph=graph_at is not None,edges=len(b.edges)))
        if dead:
            deaths.append(t)
            life=0
            last_cooked=None
            occupied=0
            new=w.reset_body()
            b.observe(new,True)
        o=new
    post=rows[b.first_graph-1:] if b.first_graph else []
    return dict(seed=seed,arm=arm,percent=percent,steps=steps,
                mean_energy=float(np.mean(energy)),deaths=len(deaths),
                death_ticks=deaths,longest_life=longest,final_life=life,
                first_process=first_process,first_cooked=first_cooked,
                first_graph=b.first_graph,first_selected=b.first_selected,
                first_completed=b.first_completed,first_reserve=b.first_reserve,
                last_cooked=last_success,cooked=events['cooked'],
                total=report(rows),post_graph=report(post),last1200=report(rows[-1200:]),
                max_gap_after_graph=max_gap_after_graph,max_occupied=max_occupied,
                complete_cycles=len(cycles),mean_cycle=float(np.mean(cycles)) if cycles else None,
                capital_loss=capital_loss,tool_ticks=tool_ticks,productive_map_min=productive_map_min,
                protected_roles=len(getattr(b,'capital_tiles',set())),protected_peak=getattr(b,'protected_peak',0),
                stats=dict(b.stats),return_latencies=getattr(b,'return_latencies',[]),
                repair_latencies=getattr(b,'repair_latencies',[]),
                return_censored=int(getattr(b,'blocked_since',None) is not None),
                repair_censored=int(getattr(b,'repair_since',None) is not None),
                hazard_cells=[dict(pos=list(p),count=n) for p,n in hazard_cells.most_common()],
                trace=tr if trace else None)


def selftest():
    from safe_evidential_experiment import selftest as fifth_test
    fifth_test()
    capital_test()
    for arm in ARMS:
        q=run(3,arm,0,80)
        assert q['total']['steps']==80
    print('PASS seven-arm smoke')


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--selftest',action='store_true')
    p.add_argument('--arms',default=','.join(ARMS))
    p.add_argument('--levels',default='0,10')
    p.add_argument('--seeds',default='3,4,5,6,7')
    p.add_argument('--steps',type=int,default=4800)
    p.add_argument('--out',default='capital_report')
    p.add_argument('--trace',action='store_true')
    a=p.parse_args()
    selftest()
    if a.selftest:
        return
    out=Path(a.out)
    out.mkdir(parents=True,exist_ok=True)
    result=[]
    for percent in map(int,a.levels.split(',')):
        for arm in a.arms.split(','):
            for seed in map(int,a.seeds.split(',')):
                path=out/f'p{percent}_{arm}_s{seed}_t{a.steps}.json'
                if path.exists():
                    q=json.loads(path.read_text())
                else:
                    q=run(seed,arm,percent,a.steps,a.trace)
                    tmp=path.with_suffix('.tmp')
                    tmp.write_text(json.dumps(q,indent=2,allow_nan=False))
                    tmp.replace(path)
                result.append({k:v for k,v in q.items() if k!='trace'})
                print(json.dumps(result[-1]),flush=True)
    (out/'runs.json').write_text(json.dumps(result,indent=2,allow_nan=False))


if __name__=='__main__':
    main()
