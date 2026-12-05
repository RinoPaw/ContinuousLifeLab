"""Few-shot schema transfer across independent anonymous worlds.

The source sends only canonical role-equality patterns and action numbers.
No source coordinates, numeric symbol identities, effect table or target map
are transferred. Both target arms have the same additional probe budget.
"""
import argparse
import json
from pathlib import Path
from collections import Counter

import numpy as np
from causal_options import OptionsAgent, distance, N
from factorial_survival import ScarcityWorld


def schemas(agent):
    agent.prepare()
    patterns=set()
    for chain in agent.chains(0):
        roles={0:0}
        def role(symbol):
            if symbol not in roles:
                roles[symbol]=len(roles)
            return roles[symbol]
        pattern=[]
        for a,tile,inv in chain:
            nxt,ntile,reward,_=agent.edges[a,tile,inv]
            pattern.append((a,role(tile),role(inv),role(nxt),role(ntile),reward>=15))
        patterns.add(tuple(pattern))
    return sorted(patterns)


def bind(mapping,roles,values):
    m=dict(mapping)
    for role,value in zip(roles,values):
        if role in m:
            if m[role]!=value:
                return None
        elif value in m.values():
            return None
        else:
            m[role]=value
    return m


def compatible(edge,rule,mapping):
    a,tile,inv=edge[0]
    nxt,ntile,reward,_=edge[1]
    act,rt,ri,rn,rnt,high=rule
    if a!=act or (reward>=15)!=high:
        return None
    return bind(mapping,(rt,ri,rn,rnt),(tile,inv,nxt,ntile))


class TransferAgent(OptionsAgent):
    def __init__(self,seed,templates):
        super().__init__(seed,'skill_committed')
        self.templates=templates
        self.guide_rng=np.random.default_rng(seed+700000)
        self.guide_stats=Counter()

    def schema_probes(self,o):
        held=o[2]
        probes=[]
        for pattern in self.templates:
            partial=[{0:0}]
            for index,rule in enumerate(pattern):
                a,rt,ri,rn,rnt,high=rule
                for m in partial:
                    if m.get(ri)!=held:
                        continue
                    tiles=[m[rt]] if rt in m else [x for x in self.tiles if x>=0 and x not in m.values()]
                    for tile in tiles:
                        key=(a,tile,held)
                        # A reliable inconsistent edge cannot instantiate this prefix.
                        if key in self.edges:
                            if compatible((key,self.edges[key]),rule,m) is None:
                                continue
                            # A consistent known edge extends the prefix below.
                            # It can still be executed to reach the next inventory.
                        probes.append((index,a,tile))
                extended=[]
                for m in partial:
                    for key,value in self.edges.items():
                        bound=compatible((key,value),rule,m)
                        if bound is not None and bound not in extended:
                            extended.append(bound)
                partial=extended
                if not partial:
                    break
        return probes

    def generic_probes(self,o):
        return [(0,a,tile) for a in (4,5) for tile in self.tiles if tile>=0]

    def probe(self,o,probes):
        best=None
        for index,a,tile in set(probes):
            route=self.route(self.pos,tile,{})
            if route is None:
                continue
            f=self.model.get((a,tile,o[2]))
            count=f.n if f else 0
            if f and f.mean<-5:
                continue
            # Prioritize advanced template prefixes; within each prefix use
            # the same novelty/distance utility as generic probes.
            score=(index,1./np.sqrt(1+count)/(1+.2*len(route)))
            key=(score,a,tile)
            if best is None or key>best[0]:
                best=(key,route[0] if route else a)
        return None if best is None else best[1]

    def action(self,o):
        if not self.lock and o[1]>25 and self.guide_rng.random()<.20:
            self.prepare()
            options=self.schema_probes(o) if self.templates else []
            a=self.probe(o,options)
            if a is not None:
                self.guide_stats['schema_probes']+=1
                return a
            a=self.probe(o,self.generic_probes(o))
            if a is not None:
                self.guide_stats['generic_probes']+=1
                return a
        return super().action(o)


def episode(w,b,steps):
    o=w.observation()
    b.observe(o,True)
    deaths=0
    first=None
    first_cooked=None
    events=Counter()
    energy=[]
    for t in range(1,steps+1):
        a=b.action(o)
        new,r,dead,event=w.step(a)
        b.learn(a,o,new,r)
        events[event]+=1
        energy.append(new[1])
        if event=='process' and first is None:
            first=t
        if event=='cooked' and first_cooked is None:
            first_cooked=t
        if dead:
            deaths+=1
            new=w.reset_body()
            b.observe(new,True)
        o=new
    return dict(deaths=deaths,mean_energy=float(np.mean(energy)),process=events['process'],
                cooked=events['cooked'],first_process=first,first_cooked=first_cooked,
                option_stats=dict(b.stats))


def run(seed,level,train_steps,test_steps):
    source=OptionsAgent(seed,'skill_committed')
    training=episode(ScarcityWorld(seed,level),source,train_steps)
    patterns=schemas(source)
    target_seed=seed+1000
    rows=[]
    for mode in ('cold','schema'):
        target=TransferAgent(target_seed,patterns if mode=='schema' else [])
        result=episode(ScarcityWorld(target_seed,level),target,test_steps)
        rows.append(dict(seed=seed,target_seed=target_seed,percent=level,mode=mode,
                         templates=len(patterns),guide_stats=dict(target.guide_stats),**result))
    return dict(seed=seed,percent=level,train_steps=train_steps,test_steps=test_steps,
                source=training,patterns=patterns,targets=rows)


def selftest():
    from survival_agent import Effect
    b=OptionsAgent(3,'skill_committed')
    for key,out,reward in [((5,1,0),(3,0),-1),((5,2,3),(4,2),-1),((4,2,4),(0,2),24)]:
        f=Effect()
        for _ in range(3):
            f.update(reward,out)
        b.model[key]=f
    pattern=schemas(b)[0]
    assert pattern[0]==(5,1,0,2,0,False)
    m=compatible(((5,6,0),(5,0,-1,1)),pattern[0],{0:0})
    assert m=={0:0,1:6,2:5}
    assert compatible(((5,5,0),(5,0,-1,1)),pattern[0],{0:0}) is None
    assert compatible(((5,3,5),(2,3,-1,1)),pattern[1],m) is not None
    print('PASS canonical schemas and injective target binding')


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--selftest',action='store_true')
    p.add_argument('--levels',default='25,10,0')
    p.add_argument('--seeds',default='3,4,5,6,7')
    p.add_argument('--train-steps',type=int,default=2400)
    p.add_argument('--test-steps',type=int,default=600)
    p.add_argument('--out',default='transfer_report')
    a=p.parse_args()
    selftest()
    if a.selftest:
        return
    out=Path(a.out)
    out.mkdir(parents=True,exist_ok=True)
    rows=[]
    for level in map(int,a.levels.split(',')):
        for seed in map(int,a.seeds.split(',')):
            path=out/f'p{level}_s{seed}_tr{a.train_steps}_te{a.test_steps}.json'
            if path.exists():
                row=json.loads(path.read_text())
            else:
                row=run(seed,level,a.train_steps,a.test_steps)
                tmp=path.with_suffix('.tmp')
                tmp.write_text(json.dumps(row,indent=2,allow_nan=False))
                tmp.replace(path)
            rows.append(row)
            print(json.dumps(row),flush=True)
    (out/'runs.json').write_text(json.dumps(rows,indent=2,allow_nan=False))


if __name__=='__main__':
    main()
