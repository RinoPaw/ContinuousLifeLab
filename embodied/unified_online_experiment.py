"""Round seven evaluator. Semantic events/identities are evaluation-only."""
import argparse
import json
from pathlib import Path
from collections import Counter
import numpy as np
from factorial_survival import ScarcityWorld
from option_diagnostics import ledger, window_report
from productive_capital import make_agent as frozen_agent
from unified_online_agent import UnifiedAgent, selftest as unified_test, N

ARMS=tuple('U'+str(m) for m in range(8))+('capital','risk_capital')
DEV=(3,4,5,6,7)
HOLDOUT=(13,14,15,16,17)
STEPS=4800


def summarize(rows):
    if not rows:
        return None
    q=window_report(rows)
    q['spill_fraction']=q['cap_spill']/max(1,q['positive_gross'])
    q['hazards_per_1000']=1000*q['hazard_loss']/15/q['steps']
    q['tools_per_1000']=1000*q['tool']/q['steps']
    return q


def coord(agent):
    if isinstance(agent,UnifiedAgent):
        return [int(agent.pos)//N,int(agent.pos)%N]
    return list(map(int,agent.pos))


def run(seed,arm,steps=STEPS,trace=False):
    w=ScarcityWorld(seed,0)
    b=UnifiedAgent(seed,int(arm[1:])) if arm.startswith('U') else frozen_agent(seed,arm)
    o=w.observation()
    b.observe(o,True)
    rows=[]
    tr=[]
    energies=[]
    deaths=[]
    events=Counter()
    first_process=None
    first_cooked=None
    last_cooked=None
    previous=None
    cycles=[]
    gap=0
    max_gap=0
    life=0
    longest=0
    first_material_loss=None
    min_material=None
    start_material=int(np.sum(w.grid==w.ids['material']))
    for t in range(1,steps+1):
        pos=coord(b)
        a=b.action(o)
        inv=int(o[2])
        new,r,dead,event=w.step(a)
        b.learn(a,o,new,r)
        row=ledger(o[1],new[1],event,dead)
        row['positive_gross']=max(0,row['gross'])
        row['tool']=int(event=='tool')
        row['harvest']=int(event=='harvest')
        row['process']=int(event=='process')
        rows.append(row)
        energies.append(float(new[1]))
        events[event]+=1
        life+=1
        longest=max(longest,life)
        if event=='process' and first_process is None:
            first_process=t
        if first_cooked is not None:
            gap+=1
            max_gap=max(max_gap,gap)
            m=int(np.sum(w.grid==w.ids['material']))
            min_material=m if min_material is None else min(min_material,m)
            if event=='tool' and first_material_loss is None:
                first_material_loss=t
        if event=='cooked':
            if first_cooked is None:
                first_cooked=t
                min_material=int(np.sum(w.grid==w.ids['material']))
            last_cooked=t
            if previous is not None:
                cycles.append(t-previous)
            previous=t
            gap=0
        if trace:
            tr.append(dict(t=t,pos=pos,next_pos=coord(b),inv=inv,next_inv=int(new[2]),
                           energy=float(o[1]),next_energy=float(new[1]),a=int(a),
                           event=event,kind=b.last_kind,dead=bool(dead),
                           material=int(np.sum(w.grid==w.ids['material']))))
        if dead:
            deaths.append(t)
            life=0
            previous=None
            new=w.reset_body()
            b.observe(new,True)
        o=new
    # Exclude the first observed success itself from the post-discovery window.
    post=rows[first_cooked:] if first_cooked else []
    result=dict(seed=seed,arm=arm,split='development' if seed in DEV else 'holdout',
                percent=0,steps=steps,mean_energy=float(np.mean(energies)),
                deaths=len(deaths),death_ticks=deaths,longest_life=longest,
                final_life=life,first_process=first_process,first_cooked=first_cooked,
                first_graph=getattr(b,'first_graph',None),last_cooked=last_cooked,
                cooked=events['cooked'],harvest=events['harvest'],process=events['process'],
                tools=events['tool'],material_initial=start_material,
                material_remaining=int(np.sum(w.grid==w.ids['material'])),
                material_min_after_cooked=min_material,first_material_loss_after_cooked=first_material_loss,
                complete_cycles=len(cycles),mean_cycle=float(np.mean(cycles)) if cycles else None,
                max_gap_after_cooked=max_gap,all=summarize(rows),
                post_cooked=summarize(post),last1200=summarize(rows[-1200:]),
                stats=dict(b.stats),model_keys=len(getattr(b,'post',{})),
                mean_abs_td=getattr(b,'abs_td',0.)/steps,
                max_weight_norm=getattr(b,'max_weight_norm',0.),
                trace=tr if trace else None)
    if isinstance(b,UnifiedAgent):
        result['reward_observations']=sum(p.rn for p in b.post.values())
        result['state_observations']=sum(p.n for p in b.post.values())
        result['upper_censored']=sum(p.upper_censored for p in b.post.values())
        result['lower_censored']=sum(p.lower_censored for p in b.post.values())
        assert result['state_observations']==steps
        assert result['reward_observations']+result['upper_censored']+result['lower_censored']==steps
    assert sum(events.values())==steps
    assert result['all']['steps']==steps
    return result


def selftest():
    unified_test()
    from productive_capital import selftest as capital_test
    from productive_capital_experiment import run as prior
    capital_test()
    for arm in ARMS:
        q=run(3,arm,80)
        assert q['all']['steps']==80
        if arm in ('capital','risk_capital'):
            old=prior(3,arm,0,80)
            for k in ('mean_energy','deaths','cooked','first_cooked','first_process','first_graph'):
                assert q[k]==old[k],(arm,k,q[k],old[k])
    print('PASS ten-arm smoke, frozen-reference parity and exact energy ledger')


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--selftest',action='store_true')
    p.add_argument('--arms',default=','.join(ARMS))
    p.add_argument('--seeds',default=','.join(map(str,DEV+HOLDOUT)))
    p.add_argument('--steps',type=int,default=STEPS)
    p.add_argument('--out',default='unified_report')
    p.add_argument('--trace',action='store_true')
    a=p.parse_args()
    if a.selftest:
        selftest()
        return
    out=Path(a.out)
    out.mkdir(exist_ok=True,parents=True)
    results=[]
    for arm in a.arms.split(','):
        assert arm in ARMS
        for seed in map(int,a.seeds.split(',')):
            path=out/f'{arm}_s{seed}_t{a.steps}.json'
            if path.exists():
                q=json.loads(path.read_text())
            else:
                q=run(seed,arm,a.steps,a.trace)
                tmp=path.with_suffix('.tmp')
                tmp.write_text(json.dumps(q,indent=2,allow_nan=False))
                tmp.replace(path)
            summary={k:v for k,v in q.items() if k!='trace'}
            results.append(summary)
            print(json.dumps(summary,allow_nan=False),flush=True)
    (out/'runs.json').write_text(json.dumps(results,indent=2,allow_nan=False))


if __name__=='__main__':
    main()
