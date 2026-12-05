"""Anonymous causal options with matched flat controls.

Only local observations, proprioception, executed actions and observed rewards
enter the controller. Event labels are used exclusively by the evaluator.
"""
import argparse
import heapq
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from survival_env import N, DIRS
from survival_agent import Agent
from factorial_survival import ScarcityWorld

MODES = ('flat_planner', 'flat_H8', 'skill_uncommitted', 'skill_committed')
GAMMA = .95
WIDTH = 8


def distance(p, q):
    return sum(min(abs(a-b), N-abs(a-b)) for a,b in zip(p,q))


class OptionsAgent(Agent):
    def __init__(self, seed, mode, memory=True, horizon=None, potential=True):
        super().__init__(seed, 'planner')
        self.mode = mode
        self.memory = memory
        self.horizon = horizon or (8 if mode == 'flat_H8' else 4)
        self.potential = potential
        self.use_options = mode.startswith('skill_')
        self.committed = mode == 'skill_committed'
        self.lock = None
        self.stats = Counter()
        self.edges = {}
        self.templates = []
        self.reward_samples = defaultdict(lambda: [0,0.])
        self._last_inv = None

    def observe(self, o, reset=False):
        if reset:
            self.pos = (0,0)
            if self.lock:
                self.stats['abort_death'] += 1
            self.lock = None
        if not self.memory:
            self.map.fill(-1)
        i,j = self.pos
        self.map[np.ix_((i+np.arange(-2,3))%N,(j+np.arange(-2,3))%N)] = o[0]
        self.visits[self.pos] += 1
        self.known.update(map(tuple,np.argwhere(self.map!=-1)))

    def prepare(self):
        self.tiles = {int(x): [tuple(p) for p in np.argwhere(self.map == x)]
                      for x in np.unique(self.map)}
        self.positive = defaultdict(list)
        self.edges = {}
        for key,f in self.model.items():
            a,tile,inv = key
            if a < 4 or not f.outcomes:
                continue
            held,ntile = f.outcomes.most_common(1)[0][0]
            count = f.outcomes[(held,ntile)]
            n,r = self.reward_samples[key]
            estimated = r/n if n else f.mean
            if estimated > 0 and f.n >= 2:
                self.positive[inv].append((tile,float(estimated)))
            # Clipped body rewards are censored for endpoint discovery.
            # Retain the original effect mean for both arms' flat simulation.
            if f.n >= 2 and count/f.n >= .75 and (held != inv or ntile != tile or estimated >= 15):
                self.edges[key] = (held,ntile,float(estimated),count/f.n)
        self.phi_cache = {}

    def phi(self, pos, inv):
        if not self.potential:
            return 0.
        key = (pos,inv)
        if key not in self.phi_cache:
            # Terminal potential shared by every arm. No privileged targets.
            best = 0.
            for tile,r in self.positive[inv]:
                cells = self.tiles.get(tile, ())
                if cells:
                    d = min(distance(pos,q) for q in cells)
                    best = max(best, r/(1+d))
            # Weak frontier term using only unmapped cells.
            unknown = self.tiles.get(-1, ())
            frontier = 1./(1+min(distance(pos,q) for q in unknown)) if unknown else 0.
            self.phi_cache[key] = .35*best + .2*frontier
        return self.phi_cache[key]

    def transition(self, node, a, initial_energy, h):
        score,pos,held,energy,edits,path,seen = node
        dst = self.dest(pos,a)
        tile = edits.get(dst,int(self.map[dst]))
        key = self.key(a,tile,held)
        f = self.model.get(key)
        count = f.n if f else 0
        r = f.mean if f else -1.
        nh = held
        ne = edits
        if a >= 4 and f and f.outcomes:
            nh,nt = f.outcomes.most_common(1)[0][0]
            ne = dict(edits)
            ne[dst] = nt
        e2 = max(0.,min(100.,energy+r))
        gain = e2-energy
        curiosity = 3. if initial_energy>70 else 1.2 if initial_energy>25 else .15
        bonus = curiosity/np.sqrt(1+count) if key not in seen else 0.
        if a < 4:
            bonus += curiosity*.7/np.sqrt(1+self.visits[dst])
        utility = gain*(1.5 if energy<25 and gain<0 else 1.)+bonus-(100. if e2<=0 else 0.)
        return (score+GAMMA**h*utility,dst,nh,e2,ne,path+(a,),seen|{key})

    def rank(self,node,initial_phi):
        score,pos,inv,energy,edits,path,seen = node
        if energy <= 0:
            return score
        return score+GAMMA**len(path)*self.phi(pos,inv)-initial_phi

    def flat(self,o):
        E,inv=o[1:3]
        init=(0.,self.pos,inv,E,{},(),frozenset())
        initial_phi=self.phi(self.pos,inv)
        beam=[init]
        for h in range(self.horizon):
            candidates=[self.transition(n,a,E,h) for n in beam if n[3]>0 for a in range(6)]
            candidates.extend(n for n in beam if n[3]<=0)
            candidates.sort(key=lambda n:self.rank(n,initial_phi),reverse=True)
            beam=candidates[:WIDTH]
        best=beam[0]
        return best[5][0],self.rate(best,initial_phi)

    def rate(self,node,initial_phi):
        # Equal per-tick normalization for macro and atomic plans.
        h=len(node[5])
        return self.rank(node,initial_phi)/sum(GAMMA**i for i in range(h))

    def route(self,pos,tile,edits):
        """Risk-aware route to a matching observed tile, no actual-world access."""
        targets=set(self.tiles.get(tile, ()))
        targets.update(q for q,x in edits.items() if x==tile)
        targets={q for q in targets if edits.get(q,int(self.map[q]))==tile}
        if not targets:
            return None
        if pos in targets:
            return ()
        # A bounded Dijkstra search. Geometry and learned move effects only.
        heap=[(0.,pos,())]
        best={pos:0.}
        while heap:
            cost,p,path=heapq.heappop(heap)
            if cost>best[p]:
                continue
            if p in targets:
                return path
            for a in range(4):
                q=self.dest(p,a)
                x=edits.get(q,int(self.map[q]))
                f=self.model.get(self.key(a,x,0))
                c=max(1.,-f.mean) if f else 1.5
                new=cost+c
                if new<best.get(q,float('inf')):
                    best[q]=new
                    heapq.heappush(heap,(new,q,path+(a,)))
        return None

    def chains(self,inv):
        """Inventory-linked paths ending in an empirically high-reward edge."""
        by=defaultdict(list)
        for key,value in self.edges.items():
            by[key[2]].append((key,value))
        found=[]
        def walk(held,path,visited):
            if len(path)>=4:
                return
            for key,(nxt,ntile,reward,reliability) in by[held]:
                ext=path+(key,)
                if reward>=15 and (len(ext)>=2 or inv!=0):
                    found.append(ext)
                if nxt!=held and nxt not in visited and reward<15:
                    walk(nxt,ext,visited|{nxt})
        walk(inv,(),{inv})
        return found

    def simulate(self,o,chain):
        E,inv=o[1:3]
        node=(0.,self.pos,inv,E,{},(),frozenset())
        initial_phi=self.phi(self.pos,inv)
        for key in chain:
            a,tile,held=key
            if node[2]!=held or key not in self.edges:
                return None
            route=self.route(node[1],tile,node[4])
            if route is None:
                return None
            for move in route:
                node=self.transition(node,move,E,len(node[5]))
                if node[3]<=3 or len(node[5])>24:
                    return None
            node=self.transition(node,a,E,len(node[5]))
            if node[3]<=3 or len(node[5])>24:
                return None
        return node,self.rate(node,initial_phi)

    def candidates(self,o):
        best=None
        chains=self.chains(o[2])
        self.stats['candidate_ticks'] += bool(chains)
        for chain in chains:
            sim=self.simulate(o,chain)
            if sim is None:
                continue
            node,rate=sim
            if best is None or rate>best[0]:
                best=(rate,chain,node[5])
        return best

    def action(self,o):
        self.prepare()
        self._executing = None
        if self.lock:
            sim=self.simulate(o,self.lock)
            if sim is not None:
                a=sim[0][5][0]
                self._executing=self.lock[0]
                self.stats['locked_ticks']+=1
                return a
            self.stats['abort_infeasible']+=1
            self.lock=None
        E=o[1]
        if self.r.random()<(.15 if E>25 else .05):
            return int(self.r.integers(6))
        a,flat_rate=self.flat(o)
        if not self.use_options:
            return a
        best=self.candidates(o)
        if best is not None and best[0]>flat_rate:
            _,chain,path=best
            self.stats['option_selected']+=1
            self._executing=chain[0]
            if self.committed:
                self.lock=chain
                self.stats['option_started']+=1
            return path[0]
        return a

    def learn(self,a,o,new,reward):
        old_lock=self.lock
        key=self.key(a,int(self.map[self.dest(self.pos,a)]),o[2])
        expected=self.edges.get(key)
        if a>=4 and 0 < new[1] < 100:
            samples=self.reward_samples[key]
            samples[0]+=1
            samples[1]+=reward
        u=super().learn(a,o,new,reward)
        if old_lock and a>=4:
            # The selected interaction must match the planned input and outcome.
            if key==old_lock[0] and expected and (new[2],int(new[0][2,2]))==expected[:2]:
                self.lock=old_lock[1:] or None
                if not self.lock:
                    self.stats['option_completed']+=1
            else:
                self.lock=None
                self.stats['abort_transition']+=1
        return u


def run(seed,mode,percent,steps, memory=True,horizon=None,potential=True):
    w=ScarcityWorld(seed,percent)
    b=OptionsAgent(seed,mode,memory,horizon,potential)
    o=w.observation()
    b.observe(o,True)
    events=Counter()
    energy=[]
    deaths=0
    first=None
    first_cooked=None
    blocks=[]
    block_events=Counter()
    block_energy=[]
    for t in range(1,steps+1):
        a=b.action(o)
        new,r,dead,event=w.step(a)
        b.learn(a,o,new,r)
        events[event]+=1
        block_events[event]+=1
        energy.append(new[1])
        block_energy.append(new[1])
        if event=='process' and first is None:
            first=t
        if event=='cooked' and first_cooked is None:
            first_cooked=t
        if dead:
            deaths+=1
            block_events['death']+=1
            new=w.reset_body()
            b.observe(new,True)
        o=new
        if t%600==0 or t==steps:
            blocks.append(dict(end=t,deaths=block_events['death'],cooked=block_events['cooked'],
                               energy=float(np.mean(block_energy))))
            block_events.clear()
            block_energy=[]
    b.prepare()
    return dict(seed=seed,mode=mode,percent=percent,steps=steps,memory=memory,
                horizon=b.horizon,potential=potential,deaths=deaths,
                mean_energy=float(np.mean(energy)),process=events['process'],
                cooked=events['cooked'],food=events['food'],first_process=first,
                first_cooked=first_cooked,learned_edges=len(b.edges),
                empty_hand_chains=len(b.chains(0)),stats=dict(b.stats),blocks=blocks)


def selftest():
    from survival_env import selftest as envtest
    from survival_agent import Effect
    envtest()
    for mode in MODES:
        b=OptionsAgent(3,mode)
        b.observe(ScarcityWorld(3,25).observation(),True)
        assert 0<=b.action(ScarcityWorld(3,25).observation())<6
    b=OptionsAgent(3,'skill_committed')
    b.map.fill(0)
    b.map[0,3]=1
    b.map[0,5]=2
    for key,out,reward in [((5,1,0),(3,0),-1),((5,2,3),(4,2),-1),((4,2,4),(0,2),24)]:
        f=Effect()
        for _ in range(3):
            f.update(reward,out)
        b.model[key]=f
    b.prepare()
    chains=b.chains(0)
    assert len(chains)==1
    o=(np.zeros((5,5),int),50.,0,0)
    sim=b.simulate(o,chains[0])
    assert sim is not None and sim[0][2]==0 and len(sim[0][5])>=6
    assert sim[0][3]>50
    assert b.phi((0,5),4)>b.phi((0,0),4)
    print('PASS anonymous edge discovery, chain composition, routing and potential')


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--selftest',action='store_true')
    p.add_argument('--modes',default=','.join(MODES))
    p.add_argument('--levels',default='25,10,0')
    p.add_argument('--seeds',default='3,4,5,6,7')
    p.add_argument('--steps',type=int,default=2400)
    p.add_argument('--out',default='options_report')
    p.add_argument('--memory-ablation',action='store_true')
    a=p.parse_args()
    selftest()
    if a.selftest:
        return
    out=Path(a.out)
    out.mkdir(parents=True,exist_ok=True)
    rows=[]
    for level in map(int,a.levels.split(',')):
        for seed in map(int,a.seeds.split(',')):
            cells=[(m,True,None) for m in a.modes.split(',')]
            if a.memory_ablation:
                cells=[('flat_planner',m,h) for m in (False,True) for h in (1,4)]
            for mode,memory,horizon in cells:
                path=out/f'p{level}_s{seed}_{mode}_m{int(memory)}_h{horizon}_t{a.steps}.json'
                if path.exists():
                    q=json.loads(path.read_text())
                else:
                    q=run(seed,mode,level,a.steps,memory,horizon)
                    tmp=path.with_suffix('.tmp')
                    tmp.write_text(json.dumps(q,indent=2,allow_nan=False))
                    tmp.replace(path)
                rows.append(q)
                print(json.dumps(q),flush=True)
    (out/'runs.json').write_text(json.dumps(rows,indent=2,allow_nan=False))


if __name__=='__main__':
    main()
