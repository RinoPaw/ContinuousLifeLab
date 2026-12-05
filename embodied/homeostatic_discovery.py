"""Fourth-round factorial: active discovery, homeostasis, adaptive evidence.

Only observation, action, body and experienced reward enter the controller.
The evaluator alone sees semantic events and the world's item identities.
"""
import argparse
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from option_diagnostics import DiagnosticAgent, ledger, window_report
from factorial_survival import ScarcityWorld

ACTIVE, HOME, ADAPT = 4, 2, 1


class LifeAgent(DiagnosticAgent):
    def __init__(self, seed, mask):
        super().__init__(seed, 'skill_risk', 2, 2)
        self.mask = mask
        self.samples = defaultdict(list)
        self.probe_target = None
        self.last_kind = 'flat'
        self.first_reserve = None
        self.episodes = Counter()
        self.recovery_since = None
        self.recoveries = []
        self.last_duration = None
        self.durations = []
        self.skill_health = defaultdict(lambda: [0,0])
        self.active_chain=None

    def observe(self,o,reset=False):
        super().observe(o,reset)
        if reset:
            self.probe_target = None
            self.last_duration = None

    def prepare(self):
        prior_graph=self.first_graph
        super().prepare()
        if not self.mask & ADAPT:
            return
        self.first_graph=prior_graph
        self.edges={}
        for k,f in self.model.items():
            a,tile,inv=k
            if a<4 or not f.outcomes:
                continue
            nxt,nt=f.outcomes.most_common(1)[0][0]
            p=f.outcomes[nxt,nt]/f.n
            if p<.8 or (len(f.outcomes)>1 and f.n<3):
                continue
            samples=self.samples.get(k,[])
            # One uncensored positive observation is provisional; a wide
            # one-sample margin avoids treating it as certainty.
            if samples:
                mean=float(np.mean(samples))
                margin=4. if len(samples)==1 else 1.64*float(np.std(samples,ddof=1))/math.sqrt(len(samples))
                lower=mean-margin
            else:
                lower=min(f.mean,14.999)
            if nxt!=inv or nt!=tile or lower>=15:
                self.edges[k]=(nxt,nt,lower,p)
        if self.first_graph is None and self.chains(0):
            self.first_graph=self.now

    def reserve_edges(self,inv):
        if inv==0:
            return []
        return [(k,v) for k,v in self.edges.items()
                if k[2]==inv and v[0]!=inv and v[2]>=15]

    def chains(self,inv):
        # Retain original chain semantics for mask=0. Active discovery may
        # explicitly prepend a known negative unlock transition.
        base=super().chains(inv)
        if self.mask & ACTIVE and inv!=0:
            for k,v in self.edges.items():
                if k[2]==inv and v[0]==0 and v[2]<15:
                    for chain in super().chains(0):
                        if len(chain)<4 and all(x[2]!=inv for x in chain):
                            base.append((k,)+chain)
        return base

    def route_cost(self,pos,path):
        cost=0.
        for a in path:
            pos=self.dest(pos,a)
            cost+=self.cost(int(self.map[pos]))
        return cost

    def choice(self,o,chain):
        sim=self.simulate(o,chain)
        if sim is None:
            return None
        node,rate=sim
        if self.mask & ADAPT:
            n,ok=self.skill_health[chain]
            rate-=.5*(n-ok)/(n+1)
        return node,rate

    def production(self,o):
        """Select a feasible observed chain, ending just before redemption."""
        best=None
        for chain in self.chains(o[2]):
            if len(chain)<2 or chain[-1][2]==0:
                continue
            # Evaluate full chain for net value, but commit only to storage.
            # Estimate value with headroom; actual prefix feasibility still uses real energy.
            value_state=(o[0],min(o[1],65.),*o[2:])
            sim=self.choice(value_state,chain)
            if sim is None:
                continue
            node,rate=sim
            if rate<=0:
                continue
            prefix=chain[:-1]
            prep=self.choice(o,prefix)
            if prep is None:
                continue
            # Prefer low predicted production cost and a high-value endpoint.
            key=(rate,-len(node[5]))
            if best is None or key>best[0]:
                best=(key,prefix,prep[0][5],len(node[5]))
        return best

    def candidates(self,o):
        if not self.mask & ADAPT:
            return super().candidates(o)
        best=None
        chains=self.chains(o[2])
        self.stats['candidate_ticks']+=bool(chains)
        for chain in chains:
            sim=self.choice(o,chain)
            if sim is None:
                continue
            node,rate=sim
            if best is None or rate>best[0]:
                best=(rate,chain,node[5])
        if best is not None and self.first_feasible is None:
            self.first_feasible=self.now
        return best

    def safe_action(self,o,allow_explore):
        """Avoid known adverse interactions and high-cost movement."""
        choices=[]
        for a in range(6):
            dst=self.dest(self.pos,a)
            tile=int(self.map[dst])
            f=self.model.get(self.key(a,tile,o[2]))
            if a>=4:
                if not f or not f.outcomes:
                    continue
                held,nt=f.outcomes.most_common(1)[0][0]
                if held!=o[2] or nt!=tile or f.mean < -2:
                    continue
            cost=self.cost(tile) if a<4 else max(1.,-f.mean)
            novelty=1/math.sqrt(1+self.visits[dst]) if a<4 else 0.
            choices.append((cost,-novelty if allow_explore else int(a<4),a))
        return min(choices)[2] if choices else int(np.argmin([self.cost(int(self.map[self.dest(self.pos,a)])) for a in range(4)]))

    def probe(self,o):
        E,inv=o[1:3]
        if E<=22:
            return None
        # Systematic coverage of observed anonymous inventory/tile pairs.
        candidates=[]
        for tile in self.tiles:
            if tile<0:
                continue
            path=self.route(self.pos,tile,{})
            if path is None:
                continue
            cost=self.route_cost(self.pos,path)
            if cost+15>=E:
                continue
            for a in (4,5):
                k=(a,tile,inv)
                f=self.model.get(k)
                n=f.n if f else 0
                if n>=1:
                    continue
                # When carrying an unknown item, investigate combinations
                # before redeeming it, provided the energy margin permits.
                priority=2 if inv!=0 and a==5 and E>35 else 1
                if inv==0 and a==4:
                    priority=0
                candidates.append((priority,-cost,-a,-tile,k,path))
        # Preserve a selected hypothesis while moving to its observed tile.
        if candidates:
            match=[x for x in candidates if x[4]==self.probe_target]
            choice=match[0] if match else max(candidates)
            _,_,_,_,k,path=choice
            self.probe_target=k
            self.stats['probe_ticks']+=1
            if not path:
                self.probe_target=None
                self.stats['hypothesis_tests']+=1
            self.last_kind='probe'
            return path[0] if path else k[0]
        self.probe_target=None
        if inv:
            # Restore reachable empty-hand state even at negative reward.
            exits=[]
            for k,f in self.model.items():
                if k[0]<4 or k[2]!=inv or not f.outcomes:
                    continue
                held,_=f.outcomes.most_common(1)[0][0]
                if held!=0:
                    continue
                path=self.route(self.pos,k[1],{})
                if path is None:
                    continue
                cost=self.route_cost(self.pos,path)+max(1.,-f.mean)
                if E>cost+5:
                    exits.append((cost,k,path))
            if exits:
                _,k,path=min(exits)
                self.stats['unlock_ticks']+=1
                self.last_kind='unlock'
                return path[0] if path else k[0]
        return None

    def choose_lock(self,chain,path,kind):
        self.lock=chain
        self.stats['option_selected']+=1
        self.stats['option_started']+=1
        self.last_kind=kind
        if self.first_selected is None:
            self.first_selected=self.now
        self.last_duration=self.now
        self.active_chain=chain
        return path[0]

    def action(self,o):
        if self.mask==0:
            a=super().action(o)
            self.last_kind=self.action_kind
            return a
        self.now+=1
        self.last_kind='flat'
        self.action_kind='flat'
        self.prepare()
        E,inv=o[1:3]
        if self.lock:
            sim=self.simulate(o,self.lock)
            if sim is not None:
                self.stats['locked_ticks']+=1
                self.last_kind='option_locked'
                return sim[0][5][0]
            self.stats['abort_infeasible']+=1
            self.lock=None
            self.recovery_since=self.now
        if self.mask & HOME:
            reserve=self.reserve_edges(inv)
            if reserve:
                # Delay redemption of a learned positive inventory state.
                candidates=[]
                for k,v in reserve:
                    path=self.route(self.pos,k[1],{})
                    if path is None:
                        continue
                    cost=self.route_cost(self.pos,path)
                    candidates.append((cost,k,path,v[2]))
                if candidates:
                    cost,k,path,value=min(candidates)
                    if E<=100-value+cost or E<=cost+20:
                        self.last_kind='reserve_redeem'
                        return self.choose_lock((k,),path+(k[0],),'reserve_redeem')
                    self.stats['reserve_ticks']+=1
                    if self.first_reserve is None:
                        self.first_reserve=self.now
                    self.last_kind='reserve_hold'
                    return self.safe_action(o, E-cost>45)
            prod=self.production(o)
            if prod is not None:
                if self.first_feasible is None:
                    self.first_feasible=self.now
                _,chain,path,duration=prod
                runway=E-duration
                # Produce before runway is depleted; above target, avoid
                # unnecessary consumption and use safe actions/exploration.
                if E<=85 or runway<=35:
                    return self.choose_lock(chain,path,'option_produce')
                self.last_kind='safe_explore'
                return self.safe_action(o,runway>20)
        if self.mask & ACTIVE and (not self.chains(0) or not self.chains(inv)):
            a=self.probe(o)
            if a is not None:
                return a
        if self.r.random()<(.15 if E>25 else .05):
            self.last_kind='random'
            return int(self.r.integers(6))
        a,flat_rate=self.flat(o)
        best=self.candidates(o)
        if best is not None and best[0]>flat_rate:
            _,chain,path=best
            return self.choose_lock(chain,path,'option_start')
        return a

    def learn(self,a,o,new,reward):
        key=self.key(a,int(self.map[self.dest(self.pos,a)]),o[2])
        if a>=4 and 0<new[1]<100:
            self.samples[key].append(float(reward))
        before=self.stats['option_completed']
        abort_before=self.stats['abort_transition']
        old=self.lock
        result=super().learn(a,o,new,reward)
        if old and a>=4:
            health=self.skill_health[self.active_chain or old]
            health[0]+=1
            health[1]+=int(self.stats['abort_transition']==abort_before)
            if self.stats['abort_transition']>abort_before:
                self.recovery_since=self.now
        if self.stats['option_completed']>before:
            if self.last_duration is not None:
                self.durations.append(self.now-self.last_duration+1)
            if self.recovery_since is not None:
                self.recoveries.append(self.now-self.recovery_since)
                self.recovery_since=None
        return result


def run(seed,mask,percent,steps,trace=False,fast_baseline=False):
    w=ScarcityWorld(seed,percent)
    b=LifeAgent(seed,mask)
    if fast_baseline:
        b.state_obs=b.reward_obs=1
    o=w.observation()
    b.observe(o,True)
    rows=[]
    tr=[]
    E=[]
    life=longest=0
    events=Counter()
    first_cooked=first_process=None
    held_start=1
    held_runs=[]
    deaths=[]
    for t in range(1,steps+1):
        inv=o[2]
        a=b.action(o)
        pos=tuple(b.pos)
        lock=bool(b.lock)
        new,r,dead,event=w.step(a)
        b.learn(a,o,new,r)
        row=ledger(o[1],new[1],event,dead)
        row['positive_gross']=max(0,row['gross'])
        row['material_held']=int(inv==w.ids['material'])
        row['productive_held']=int(inv==w.ids['cooked'])
        rows.append(row)
        E.append(new[1])
        events[event]+=1
        life+=1
        longest=max(longest,life)
        if event=='process' and first_process is None:
            first_process=t
        if event=='cooked' and first_cooked is None:
            first_cooked=t
        if new[2]!=inv or dead:
            held_runs.append(dict(start=held_start,end=t,inv=int(inv),death=bool(dead)))
            held_start=t+1
        if trace:
            tr.append(dict(t=t,pos=list(pos),inv=int(inv),next_inv=int(new[2]),
                           energy=float(o[1]),next_energy=float(new[1]),a=a,event=event,
                           kind=b.last_kind,lock=lock,dead=bool(dead),
                           graph=b.first_graph is not None,edges=len(b.edges)))
        if dead:
            deaths.append(t)
            life=0
            new=w.reset_body()
            b.observe(new,True)
        o=new
    held_runs.append(dict(start=held_start,end=steps,inv=int(o[2]),death=False))
    total=window_report(rows)
    last=window_report(rows[-1200:])
    for report in (total,last):
        report['spill_fraction']=report['cap_spill']/max(1,report['positive_gross'])
    result=dict(seed=seed,mask=mask,percent=percent,steps=steps,mean_energy=float(np.mean(E)),
                deaths=len(deaths),longest_life=longest,final_life=life,first_process=first_process,
                first_cooked=first_cooked,first_graph=b.first_graph,first_feasible=b.first_feasible,
                first_selected=b.first_selected,first_completed=b.first_completed,
                first_reserve=b.first_reserve,cooked=events['cooked'],total=total,last1200=last,
                stats=dict(b.stats),death_ticks=deaths,material_id=int(w.ids['material']),
                max_material_hold=max((x['end']-x['start']+1 for x in held_runs if x['inv']==w.ids['material']),default=0),
                mean_option_duration=float(np.mean(b.durations)) if b.durations else None,
                recovery_ticks=b.recoveries,skill_health=[dict(chain=[list(k) for k in chain],attempted=n,successful=ok) for chain,(n,ok) in b.skill_health.items()])
    if trace:
        result['trace']=tr
        result['held_runs']=held_runs
        result['ids']=w.ids
    return result


def selftest():
    from option_diagnostics import selftest as original
    original()
    for mask in range(8):
        q=run(3,mask,0,12)
        assert q['total']['steps']==12
    from option_diagnostics import run as baseline
    a=baseline(3,'skill_risk',0,60,2,2)
    b=run(3,0,0,60)
    assert a['mean_energy']==b['mean_energy'] and a['deaths']==b['deaths']
    print('PASS all factorial switches and baseline parity')


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--selftest',action='store_true')
    p.add_argument('--masks',default='0,1,2,3,4,5,6,7')
    p.add_argument('--levels',default='0,10,25')
    p.add_argument('--seeds',default='3,4,5,6,7')
    p.add_argument('--steps',type=int,default=4800)
    p.add_argument('--out',default='life_report')
    p.add_argument('--trace',action='store_true')
    p.add_argument('--fast-baseline',action='store_true')
    a=p.parse_args()
    selftest()
    if a.selftest:
        return
    out=Path(a.out)
    out.mkdir(parents=True,exist_ok=True)
    for level in map(int,a.levels.split(',')):
        for seed in map(int,a.seeds.split(',')):
            for mask in map(int,a.masks.split(',')):
                path=out/f'p{level}_s{seed}_m{mask}_t{a.steps}_fast{int(a.fast_baseline)}.json'
                if path.exists():
                    q=json.loads(path.read_text())
                else:
                    q=run(seed,mask,level,a.steps,a.trace,a.fast_baseline)
                    tmp=path.with_suffix('.tmp')
                    tmp.write_text(json.dumps(q,indent=2,allow_nan=False))
                    tmp.replace(path)
                print(json.dumps({k:v for k,v in q.items() if k not in ('trace','held_runs','ids')}),flush=True)


if __name__=='__main__':
    main()
