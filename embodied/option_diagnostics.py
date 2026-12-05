"""Paired navigation x temporal abstraction controls and exact energy accounting.

No event labels or uncapped rewards enter the learner. Evaluator reconstructs
gross energy from public environment dynamics and verifies the clamp every tick.
"""
import argparse
import heapq
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from causal_options import OptionsAgent, distance, N
from factorial_survival import ScarcityWorld

CELLS = ('flat_geometric', 'flat_risk', 'skill_geometric', 'skill_risk')
CONFIRM = ('2:2', '1:2', '1:1')


class DiagnosticAgent(OptionsAgent):
    def __init__(self, seed, cell, state_obs=2, reward_obs=2):
        super().__init__(seed,'skill_committed' if cell.startswith('skill') else 'flat_planner')
        self.risk = cell.endswith('risk')
        self.state_obs = state_obs
        self.reward_obs = reward_obs
        self.cell = cell
        self.now = 0
        self.first_graph = None
        self.first_feasible = None
        self.first_selected = None
        self.first_completed = None
        self.action_kind = 'flat'

    def prepare(self):
        super().prepare()
        # Same graph confirmation rules in all four arms.
        self.edges = {}
        self.positive = defaultdict(list)
        for key,f in self.model.items():
            a,tile,inv=key
            if a<4 or not f.outcomes:
                continue
            held,ntile=f.outcomes.most_common(1)[0][0]
            consistency=f.outcomes[held,ntile]/f.n
            n,total=self.reward_samples[key]
            # Require uncensored samples for high-reward endpoint confirmation.
            mean=total/n if n>=self.reward_obs else min(f.mean,14.999)
            map_mean=total/n if n else f.mean
            if f.n>=2 and map_mean>0:
                self.positive[inv].append((tile,float(map_mean)))
            if f.n>=self.state_obs and consistency>=.75 and (held!=inv or ntile!=tile or mean>=15):
                self.edges[key]=(held,ntile,float(mean),consistency)
        self.fields={}
        self.phi_cache={}
        if self.first_graph is None and self.chains(0):
            self.first_graph=self.now

    def cost(self,tile):
        if not self.risk:
            return 1.
        f=self.model.get(self.key(0,tile,0))
        return max(1.,-f.mean) if f else 1.5

    def field(self,tile,edits=None):
        # Reverse multi-source shortest path: cost of entering destination.
        # Flat and skill arms use the identical field at each navigation level.
        edits=edits or {}
        cache_key=(tile,tuple(sorted(edits.items())))
        if cache_key in self.fields:
            return self.fields[cache_key]
        targets=set(self.tiles.get(tile,()))
        targets.update(q for q,x in edits.items() if x==tile)
        targets={q for q in targets if edits.get(q,int(self.map[q]))==tile}
        if not self.risk:
            dist={(i,j):min(distance((i,j),q) for q in targets) for i in range(N) for j in range(N)} if targets else {}
            self.fields[cache_key]=dist
            return dist
        dist={}
        heap=[]
        for q in targets:
            dist[q]=0.
            heapq.heappush(heap,(0.,q))
        while heap:
            d,q=heapq.heappop(heap)
            if d!=dist[q]:
                continue
            weight=self.cost(edits.get(q,int(self.map[q])))
            for a in range(4):
                p=self.dest(q,a)
                new=d+weight
                if new<dist.get(p,float('inf')):
                    dist[p]=new
                    heapq.heappush(heap,(new,p))
        self.fields[cache_key]=dist
        return dist

    def phi(self,pos,inv):
        if not self.potential:
            return 0.
        key=pos,inv
        if key not in self.phi_cache:
            best=max((r/(1+self.field(tile).get(pos,float('inf')))
                      for tile,r in self.positive[inv]),default=0.)
            frontier=1/(1+self.field(-1).get(pos,float('inf')))
            self.phi_cache[key]=.35*best+.2*frontier
        return self.phi_cache[key]

    def route(self,pos,tile,edits):
        field=self.field(tile,edits)
        if pos not in field:
            return None
        path=[]
        while field[pos]>0:
            choices=[]
            for a in range(4):
                dst=self.dest(pos,a)
                d=field.get(dst,float('inf'))
                cost=self.cost(edits.get(dst,int(self.map[dst])))
                choices.append((cost+d,a,dst))
            _,a,dst=min(choices)
            assert field[dst]<field[pos]
            path.append(a)
            pos=dst
        return tuple(path)

    def candidates(self,o):
        best=super().candidates(o)
        if best is not None and self.first_feasible is None:
            self.first_feasible=self.now
        return best

    def action(self,o):
        self.now+=1
        self.action_kind='flat'
        had_lock=bool(self.lock)
        before=self.stats['option_selected']
        a=super().action(o)
        if self.stats['option_selected']>before:
            self.action_kind='option_start'
            if self.first_selected is None:
                self.first_selected=self.now
        elif had_lock and self.lock:
            self.action_kind='option_locked'
        return a

    def learn(self,a,o,new,reward):
        before=self.stats['option_completed']
        result=super().learn(a,o,new,reward)
        if self.stats['option_completed']>before and self.first_completed is None:
            self.first_completed=self.now
        return result


def ledger(old,new,event,dead):
    # Exact environment accounting; reward only used to distinguish raw outcome.
    delta=new-old
    gross={'food':20,'cooked':25,'hazard':-15,'misuse':-12}.get(event,0)
    if event=='raw':
        gross=4 if delta>=0 else -6
    unclamped=old+gross-1
    assert abs(new-max(0,min(100,unclamped)))<1e-8,(old,new,event,gross)
    spill=max(0,unclamped-100)
    floor=max(0,-unclamped)
    reset=100 if dead else 0
    return dict(steps=1,gross=gross,metabolism=1,net_before_clamp=gross-1,
                cap_spill=spill,floor_deficit=floor,reset_credit=reset,
                actual_delta=delta,death=int(dead),hazard_loss=15*(event=='hazard'),
                misuse_loss=12*(event=='misuse'),cooked=int(event=='cooked'))


def window_report(rows):
    if not rows:
        return None
    total=Counter()
    for r in rows:
        total.update(r)
    s=dict(total)
    s['gross_net_per_step']=s['net_before_clamp']/s['steps']
    s['actual_delta_per_step_excluding_reset']=s['actual_delta']/s['steps']
    s['deaths_per_600']=600*s['death']/s['steps']
    # Conservation across reset boundaries.
    assert abs(s['actual_delta']-(s['net_before_clamp']-s['cap_spill']+s['floor_deficit']))<1e-6
    return s


def run(seed,cell,percent,steps,state_obs,reward_obs):
    w=ScarcityWorld(seed,percent)
    b=DiagnosticAgent(seed,cell,state_obs,reward_obs)
    o=w.observation()
    b.observe(o,True)
    rows=[]
    energies=[]
    first_process=first_cooked=None
    previous_cooked=None
    cycles=[]
    cycle=Counter()
    interrupted=0
    events=Counter()
    for t in range(1,steps+1):
        a=b.action(o)
        new,r,dead,event=w.step(a)
        b.learn(a,o,new,r)
        row=ledger(o[1],new[1],event,dead)
        row['option_action']=int(b.action_kind.startswith('option'))
        rows.append(row)
        events[event]+=1
        energies.append(new[1])
        if previous_cooked is not None:
            cycle['ticks']+=1
            if a<4:
                cycle['move']+=1
                cycle['option_move']+=int(row['option_action'])
            elif event in ('harvest','process','cooked'):
                cycle['productive_interact']+=1
            else:
                cycle['other_interact']+=1
        if event=='process' and first_process is None:
            first_process=t
        if event=='cooked':
            if first_cooked is None:
                first_cooked=t
            if previous_cooked is not None:
                assert cycle['ticks']==t-previous_cooked
                assert cycle['ticks']==cycle['move']+cycle['productive_interact']+cycle['other_interact']
                cycles.append(dict(start=previous_cooked,end=t,**cycle))
            previous_cooked=t
            cycle=Counter()
        if dead:
            if previous_cooked is not None:
                interrupted+=1
            previous_cooked=None
            cycle=Counter()
            new=w.reset_body()
            b.observe(new,True)
        o=new
    b.now=steps+1
    b.prepare()
    graph=b.first_graph
    # prepare after the final action can first detect a graph at the final
    # observation; no post-discovery action exists in that case.
    phases={'all':window_report(rows),'last600':window_report(rows[-600:]),
            'pre_graph':window_report(rows[:graph-1] if graph else rows),
            'post_graph':window_report(rows[graph-1:] if graph else []),
            'post_first_selection':window_report(rows[b.first_selected-1:] if b.first_selected else [])}
    summaries={}
    for name,start in [('all',0),('last600',max(0,steps-600)),('post_graph',graph)]:
        if start is None:
            summaries[name]=None
            continue
        rr=[c for c in cycles if c['start']>=start]
        summaries[name]=dict(n=len(rr),**{k:float(np.mean([c.get(k,0) for c in rr])) if rr else None
                                         for k in ('ticks','move','option_move','productive_interact','other_interact')})
    return dict(seed=seed,cell=cell,percent=percent,steps=steps,state_obs=state_obs,
                reward_obs=reward_obs,mean_energy=float(np.mean(energies)),
                deaths=events.get('death',sum(x['death'] for x in rows)),
                cooked=events['cooked'],first_process=first_process,first_cooked=first_cooked,
                first_graph=graph,first_feasible=b.first_feasible,
                first_selected=b.first_selected,first_completed=b.first_completed,
                phases=phases,cycle_summaries=summaries,cycles=cycles,
                interrupted_cycles=interrupted,censored_final_cycle=previous_cooked is not None,
                stats=dict(b.stats),graph_audit=[dict(key=list(k),observations=f.n,modal=list(f.outcomes.most_common(1)[0][0]),\n                consistency=f.outcomes.most_common(1)[0][1]/f.n,clipped_mean=f.mean,\n                uncensored_count=b.reward_samples[k][0],uncensored_mean=(b.reward_samples[k][1]/b.reward_samples[k][0] if b.reward_samples[k][0] else None),\n                in_graph=k in b.edges) for k,f in b.model.items() if k[0]>=4 and f.outcomes])


def selftest():
    from causal_options import selftest as original
    original()
    for e,old,new,dead in [('cooked',90,100,False),('hazard',8,0,True),
                           ('raw',100,100,False),('raw',4,0,True),('none',50,49,False)]:
        ledger(old,new,e,dead)
    for cell in CELLS:
        b=DiagnosticAgent(3,cell)
        b.map.fill(0)
        b.map[0,3]=1
        b.prepare()
        path=b.route((0,0),1,{})
        assert len(path)==3
    print('PASS matched navigation fields and exact energy ledger')


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--selftest',action='store_true')
    p.add_argument('--cells',default=','.join(CELLS))
    p.add_argument('--levels',default='0,10,25')
    p.add_argument('--seeds',default='3,4,5,6,7')
    p.add_argument('--steps',type=int,default=2400)
    p.add_argument('--confirm',default='2:2')
    p.add_argument('--out',default='diagnostics_report')
    a=p.parse_args()
    selftest()
    if a.selftest:
        return
    out=Path(a.out)
    out.mkdir(parents=True,exist_ok=True)
    rows=[]
    for level in map(int,a.levels.split(',')):
        for seed in map(int,a.seeds.split(',')):
            for cell in a.cells.split(','):
                for spec in a.confirm.split(','):
                    s,r=map(int,spec.split(':'))
                    path=out/f'p{level}_s{seed}_{cell}_sobs{s}_robs{r}_t{a.steps}.json'
                    if path.exists():
                        q=json.loads(path.read_text())
                    else:
                        q=run(seed,cell,level,a.steps,s,r)
                        tmp=path.with_suffix('.tmp')
                        tmp.write_text(json.dumps(q,indent=2,allow_nan=False))
                        tmp.replace(path)
                    rows.append(q)
                    print(json.dumps({k:v for k,v in q.items() if k not in ('cycles','graph_audit')}),flush=True)
    (out/'runs.json').write_text(json.dumps(rows,indent=2,allow_nan=False))


if __name__=='__main__':
    main()
