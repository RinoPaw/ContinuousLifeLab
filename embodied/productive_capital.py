"""Sixth-round controls: preserve productive infrastructure and repair evidence search.

All capital roles are derived from observed reusable intermediate transitions
in complete high-reward chains. No environmental item identities are used.
The evidence repair changes acquisition scheduling only, not the posterior.
"""
import math
from collections import Counter

from safe_evidential_agent import SafeLifeAgent
from homeostatic_discovery import LifeAgent

ARMS=('baseline','capital','risk','risk_capital','full','full_repair','integrated')


class CapitalEvidenceAgent(SafeLifeAgent):
    def __init__(self,seed,arm):
        super().__init__(seed,'full' if arm in ('full_repair','integrated') else 'risk')
        self.arm=arm
        self.hard_risk=arm!='capital'
        self.protect=arm in ('capital','risk_capital','integrated')
        self.repair_evidence=arm in ('full_repair','integrated')
        self.capital_tiles=set()
        self.capital_edges=set()
        self.protected_peak=0
        self.probe_last={}
        self.probe_streak=0

    def prepare(self):
        super().prepare()
        if not self.protect:
            return
        # Learn reusable input roles only from inventory-changing intermediate
        # edges on a known complete rewarding chain. Retain learned roles even
        # when a particular location temporarily disappears from the map.
        for chain in self.chains(0):
            if len(chain)<3:
                continue
            for k in chain[:-1]:
                if k not in self.edges:
                    continue
                held=k[2]
                nxt,nt,_,_=self.edges[k]
                if held!=0 and nxt!=0 and nxt!=held and nt==k[1]:
                    self.capital_tiles.add(k[1])
                    self.capital_edges.add(k)
        self.protected_peak=max(self.protected_peak,sum(len(self.tiles.get(t,())) for t in self.capital_tiles))

    def destroys_capital(self,key):
        if not self.protect or key[0]<4 or key[1] not in self.capital_tiles:
            return False
        f=self.model.get(key)
        if not f or not f.outcomes:
            # Conservative after learning a reusable role: do not try unknown
            # interactions on productive infrastructure in this ablation.
            return True
        (_,nt),count=f.outcomes.most_common(1)[0]
        return nt!=key[1] or count/f.n<.75

    def transition(self,node,a,initial_energy,h):
        dst=self.dest(node[1],a)
        tile=node[4].get(dst,int(self.map[dst]))
        result=super().transition(node,a,initial_energy,h)
        if self.destroys_capital(self.key(a,tile,node[2])):
            # Constrain the simulated path, without altering world rewards.
            return (-1e6,result[1],result[2],0.,*result[4:])
        return result

    def capital_guard(self,o,a):
        key=self.key(a,int(self.map[self.dest(self.pos,a)]),o[2])
        if not self.destroys_capital(key):
            return a
        self.stats['capital_veto']+=1
        if self.lock:
            self.stats['capital_abort']+=1
            self.lock=None
        self.last_kind='capital_veto'
        # Re-evaluate only feasible first actions, without consuming a
        # productive tile or deliberately entering a learned hazard.
        candidates=[]
        for k in range(6):
            dst=self.dest(self.pos,k)
            tile=int(self.map[dst])
            if self.destroys_capital(self.key(k,tile,o[2])):
                continue
            if k<4 and self.hard_risk and not math.isfinite(self.cost(tile)):
                continue
            f=self.model.get(self.key(k,tile,o[2]))
            if k>=4 and (not f or not f.outcomes):
                continue
            score=(f.mean if f else -1.)+.1/(1+self.visits[dst])
            candidates.append((score,-k))
        if candidates:
            return -max(candidates)[1]
        # In an isolated state, avoid infrastructure loss if any movement
        # is available; disclose this emergency safety exception.
        self.stats['capital_emergency']+=1
        return min(range(4),key=lambda k:self.harm.get(int(self.map[self.dest(self.pos,k)]),0.))

    def guard(self,o,a):
        return self.capital_guard(o,super().guard(o,a))

    def acquisition(self,key):
        ev=self.evidence[key]
        state,reward,surprise=ev.information()
        mu,sd,lower=ev.reward()
        if not ev.total:
            # Novel combinations receive high initial value independent of
            # the reward prior; a carried item favors combination tests.
            return 4.+float(key[2]!=0 and key[0]==5)
        outcome,p=ev.modal()
        change=outcome is not None and outcome!=(key[2],key[1])
        useful=change or mu>5
        terminal=bool(ev.rewards) and mu>=8 and lower<15
        # A capped posterior window must not maintain a permanent positive
        # exploration floor for thousands of identical no-op observations.
        discount=1./math.sqrt(1.+ev.total)
        score=(3*state+.12*reward+2*surprise)*discount
        if terminal:
            score+=2.5/(1+.12*len(ev.rewards))
        elif change and p<.8:
            score+=1.5/(1+.15*ev.total)
        if not useful:
            score*=.15
        return score

    def evidential_probe(self,o):
        if not self.repair_evidence:
            return super().evidential_probe(o)
        E,inv=o[1:3]
        options=[]
        for tile in self.tiles:
            if tile<0:
                continue
            path=self.route(self.pos,tile,{})
            if path is None:
                continue
            cost=self.path_cost(self.pos,path)
            if E<=cost+max(8.,min(20.,self.runway())):
                continue
            for a in (4,5):
                key=(a,tile,inv)
                if self.destroys_capital(key):
                    continue
                ev=self.evidence[key]
                raw=self.acquisition(key)
                age=self.now-self.probe_last.get(key,-1000)
                # Reacquire surprising or promising evidence, but prevent
                # an immediately repeated test from monopolizing the policy.
                if ev.total and age<3 and ev.surprise<.2:
                    raw*=.3
                if inv==0 and a==4 and not ev.total:
                    raw*=.55
                f=self.model.get(key)
                if f and f.mean<-5:
                    raw-=.12*abs(f.mean)
                score=raw/(1+.12*cost)
                if score>.025:
                    options.append((score,-cost,-a,-tile,key,path))
        # Allow safe frontier exploration when candidate information value
        # is exhausted. Distance cost competes with known tests.
        frontier=self.route(self.pos,-1,{})
        frontier_score=0.
        if frontier:
            cost=self.path_cost(self.pos,frontier)
            if E>cost+max(10.,min(20.,self.runway())):
                frontier_score=.5/(1+.12*cost)
        if not options or frontier_score>max(options)[0]:
            if frontier_score:
                self.probe_target=None
                self.stats['frontier_ticks']+=1
                self.last_kind='evidence_frontier'
                return frontier[0]
            return None
        choice=max(options)
        # Keep a target while navigating, not after completing its test.
        prior=[x for x in options if x[4]==self.probe_target and x[5]]
        if prior and prior[0][0]>=.85*choice[0]:
            choice=prior[0]
        _,_,_,_,key,path=choice
        self.probe_target=key if path else None
        self.last_kind='evidential_probe'
        self.stats['probe_ticks']+=1
        if not path:
            self.stats['hypothesis_tests']+=1
            self.stats['repeat_verifications']+=int(self.evidence[key].total>0)
            self.probe_last[key]=self.now
        return path[0] if path else key[0]

    def learn(self,a,o,new,reward):
        dst=self.dest(self.pos,a)
        tile=int(self.map[dst])
        if a>=4 and tile in self.capital_tiles and int(new[0][2,2])!=tile:
            self.stats['capital_observed_loss']+=1
        if self.repair_evidence and self.last_kind=='evidential_probe' and a>=4:
            if (new[2],int(new[0][2,2]))==(o[2],tile) and reward<=0:
                self.stats['probe_no_effect']+=1
        return super().learn(a,o,new,reward)


def make_agent(seed,arm):
    if arm=='baseline':
        return LifeAgent(seed,7)
    if arm in ('risk','full'):
        return SafeLifeAgent(seed,arm)
    return CapitalEvidenceAgent(seed,arm)


def selftest():
    from survival_agent import Effect
    b=CapitalEvidenceAgent(3,'capital')
    b.map.fill(0)
    b.map[0,1]=1
    b.map[0,3]=2
    # Anonymous synthetic harvest, reusable processing and high reward.
    for k,out,r in [((5,1,0),(3,0),-1),((5,2,3),(4,2),-1),((4,0,4),(0,0),24),
                    ((5,2,0),(5,0),-1)]:
        f=Effect()
        for _ in range(4):
            f.update(r,out)
            b.samples[k].append(r)
        b.model[k]=f
    b.prepare()
    assert b.capital_tiles=={2},b.capital_tiles
    assert b.destroys_capital((5,2,0))
    assert not b.destroys_capital((5,2,3))
    assert not b.destroys_capital((5,1,0))
    b=CapitalEvidenceAgent(3,'full_repair')
    for _ in range(128):
        b.evidence[(4,0,0)].update((0,0),-1)
    assert b.acquisition((5,1,0))>20*b.acquisition((4,0,0))
    print('PASS anonymous productive capital, safe productive interaction and diminishing no-op acquisition')
