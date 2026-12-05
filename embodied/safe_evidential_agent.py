"""Fifth-round safe/evidential controller; four preregistered arms.

The baseline is the unchanged fourth-round LifeAgent(mask=7).
Risk and reachability are independent additions. Full also changes evidence
acquisition and homeostatic scheduling. Controller never sees semantic IDs,
events, regeneration timers or the evaluator's energy ledger.
"""
import heapq
import math
from collections import Counter, defaultdict, deque

import numpy as np
from homeostatic_discovery import LifeAgent
from evidential_model import Evidence

ARMS=('baseline','risk','reach','full')


class SafeLifeAgent(LifeAgent):
    def __init__(self,seed,arm):
        super().__init__(seed,7)
        assert arm in ARMS and arm!='baseline'
        self.arm=arm
        self.hard_risk=arm in ('risk','full')
        self.reach=arm in ('reach','full')
        self.unified=arm=='full'
        self.harm=defaultdict(float)
        self.evidence=defaultdict(Evidence)
        self.recent_cycles=deque(maxlen=16)
        self.last_redemption=None
        self.last_source=None
        self.pending_pair=None
        self.pairs=Counter()
        self.clear_target=None
        self.blocked_since=None
        self.return_latencies=[]
        self.unknown_since=None
        self.repair_since=None
        self.repair_latencies=[]

    def observe(self,o,reset=False):
        super().observe(o,reset)
        if reset:
            if self.blocked_since is not None:
                self.stats['return_censored_death']+=1
            if self.repair_since is not None:
                self.stats['repair_censored_death']+=1
            self.blocked_since=None
            self.repair_since=None
            self.clear_target=None
            self.last_redemption=None
            self.last_source=None
            self.pending_pair=None

    def cost(self,tile):
        if self.hard_risk and self.harm.get(tile,0)>0:
            return float('inf')
        return super().cost(tile)

    def path_cost(self,pos,path,edits=None):
        edits=edits or {}
        total=0.
        for a in path:
            pos=self.dest(pos,a)
            total+=self.cost(edits.get(pos,int(self.map[pos])))
        return total

    def transition(self,node,a,initial_energy,h):
        result=super().transition(node,a,initial_energy,h)
        if a<4 and self.hard_risk:
            dst=result[1]
            tile=node[4].get(dst,int(self.map[dst]))
            if self.harm.get(tile,0)>0:
                # Infeasible rollout, not an artificial environmental reward.
                return (-1e6,result[1],result[2],0.,*result[4:])
        return result

    def prepare(self):
        prior=self.first_graph
        super().prepare()
        if not self.unified:
            return
        self.first_graph=prior
        self.edges={}
        self.positive=defaultdict(list)
        for key,ev in self.evidence.items():
            if key[0]<4 or not ev.total:
                continue
            outcome,p=ev.modal()
            if outcome is None:
                continue
            nxt,nt=outcome
            _,tile,inv=key
            mu,sd,lo=ev.reward()
            if mu>0 and ev.rewards:
                self.positive[inv].append((tile,mu))
            if p>=.65 and (nxt!=inv or nt!=tile or lo>=15):
                self.edges[key]=(nxt,nt,lo,p)
        self.phi_cache={}
        self.fields={}
        if self.first_graph is None and self.chains(0):
            self.first_graph=self.now

    def choice(self,o,chain):
        sim=super().choice(o,chain)
        if sim is None or not self.unified or not chain:
            return sim
        node,rate=sim
        terminal=self.edges.get(chain[-1])
        if terminal and terminal[2]>=15:
            lower=sum(self.edges[k][2] for k in chain)
            lower-=sum(a<4 for a in node[5])
            if lower<=0:
                return None
            n,ok=self.skill_health[chain]
            rate=lower/len(node[5])-.5*(n-ok)/(n+1)
        return node,rate

    def return_plan(self,pos,inv,edits=None):
        """Cheapest observed inventory-changing path to entry; no oracle."""
        if inv==0:
            return 0.,()
        best=None
        def walk(p,held,changed,seen,spent,path,depth):
            nonlocal best
            if held==0:
                if best is None or spent<best[0]:
                    best=spent,path
                return
            if depth>=3 or (best is not None and spent>=best[0]):
                return
            for key,f in self.model.items():
                a,tile,source=key
                if a<4 or source!=held or not f.outcomes:
                    continue
                (nxt,nt),count=f.outcomes.most_common(1)[0]
                if nxt==held or nxt in seen or count/f.n<.75:
                    continue
                route=self.route(p,tile,changed)
                if route is None:
                    continue
                cost=self.path_cost(p,route,changed)
                if not math.isfinite(cost):
                    continue
                dest=p
                for move in route:
                    dest=self.dest(dest,move)
                new_edits=dict(changed)
                new_edits[dest]=nt
                # Conservative prefix energy demand: ignore positive credits.
                loss=max(0.,-f.mean)
                if self.unified and self.evidence[key].rewards:
                    loss=max(loss,-self.evidence[key].reward()[2])
                walk(dest,nxt,new_edits,seen|{nxt},spent+cost+loss,
                     path+route+(a,),depth+1)
        walk(pos,inv,edits or {},{inv},0.,(),0)
        return best

    def usable(self,o):
        for chain in self.chains(o[2]):
            if self.choice(o,chain) is not None:
                return True
        return False

    def recovery_action(self,o):
        if not self.reach or self.first_graph is None or not o[2] or self.lock:
            return None
        if self.usable(o):
            if self.blocked_since is not None:
                self.return_latencies.append(self.now-self.blocked_since)
                self.blocked_since=None
            return None
        if self.blocked_since is None:
            self.blocked_since=self.now
        plan=self.return_plan(self.pos,o[2])
        if plan is not None and plan[1] and o[1]>plan[0]:
            self.stats['return_ticks']+=1
            self.last_kind='return_entry'
            return plan[1][0]
        self.stats['return_unverified_ticks']+=1
        return None

    def pickup_allowed(self,o,a):
        if not self.reach or self.first_graph is None or o[2]!=0 or a<4:
            return True
        tile=int(self.map[self.pos])
        f=self.model.get((a,tile,0))
        if not f or not f.outcomes:
            # Bounded probing only when there is no usable production plan.
            # Unknown outcomes cannot be certified in advance.
            return not self.usable(o) and o[1]>self.runway()+20
        (nxt,nt),count=f.outcomes.most_common(1)[0]
        if nxt==0:
            return True
        plan=self.return_plan(self.pos,nxt,{self.pos:nt})
        return plan is not None and o[1]>plan[0]+5

    def fallback(self,o):
        # This never deliberately takes an unknown interaction after the gate.
        prod=self.production(o)
        if prod is not None:
            _,chain,path,_=prod
            if path[0]<4 or self.pickup_allowed(o,path[0]):
                return self.choose_lock(chain,path,'option_produce')
        a=self.safe_action(o,True)
        if a<4 or self.pickup_allowed(o,a):
            return a
        moves=[(self.cost(int(self.map[self.dest(self.pos,m)])),m) for m in range(4)]
        return min(moves)[1]

    def guard(self,o,a):
        if self.hard_risk and a<4:
            dst=self.dest(self.pos,a)
            tile=int(self.map[dst])
            authorized=self.clear_target is not None and dst==self.clear_target[0] and self.last_kind=='clearance'
            if self.harm.get(tile,0)>0 and not authorized:
                self.stats['hazard_veto']+=1
                if self.lock:
                    self.stats['abort_safety']+=1
                    self.lock=None
                alternatives=[]
                for m in range(4):
                    q=self.dest(self.pos,m)
                    c=self.cost(int(self.map[q]))
                    if math.isfinite(c):
                        alternatives.append((c,self.visits[q],m))
                if alternatives:
                    self.last_kind='safety_veto'
                    a=min(alternatives)[2]
                else:
                    # If isolated, a known harmless no-op can wait;
                    # otherwise take the least observed damage emergency exit.
                    safe=[]
                    for k in (4,5):
                        f=self.model.get((k,int(self.map[self.pos]),o[2]))
                        if f and f.outcomes and f.mean>=-2 and f.outcomes.most_common(1)[0][0]==(o[2],int(self.map[self.pos])):
                            safe.append(k)
                    if safe:
                        a=safe[0]
                    else:
                        self.stats['emergency_risky_moves']+=1
                        a=min(range(4),key=lambda m:self.harm.get(int(self.map[self.dest(self.pos,m)]),0))
        if not self.pickup_allowed(o,a):
            self.stats['pickup_veto']+=1
            self.lock=None
            self.last_kind='pickup_veto'
            a=self.fallback(o)
            if not self.pickup_allowed(o,a):
                self.lock=None
                a=min(range(4),key=lambda m:self.cost(int(self.map[self.dest(self.pos,m)])))
        return a

    def point_route(self,start,target,edits=None,allow_target=False):
        edits=edits or {}
        heap=[(0.,start,())]
        seen={start:0.}
        while heap:
            cost,pos,path=heapq.heappop(heap)
            if cost!=seen[pos]:
                continue
            if pos==target:
                return cost,path
            for a in range(4):
                dst=self.dest(pos,a)
                tile=edits.get(dst,int(self.map[dst]))
                c=self.cost(tile)
                if dst==target and allow_target and not math.isfinite(c):
                    c=1+self.harm[tile]
                nc=cost+c
                if nc<seen.get(dst,float('inf')):
                    seen[dst]=nc
                    heapq.heappush(heap,(nc,dst,path+(a,)))
        return None

    def clearance(self,o):
        if not self.hard_risk or self.lock or o[2]==0:
            return None
        E,inv=o[1:3]
        if self.clear_target is not None:
            target,key=self.clear_target
            if inv!=key[2] or E<self.runway()+5 or int(self.map[target])!=key[1]:
                self.clear_target=None
                return None
            route=self.point_route(self.pos,target,allow_target=True)
            if route is None or E<route[0]+self.runway()+5:
                self.clear_target=None
                return None
            self.last_kind='clearance'
            return route[1][0] if route[1] else key[0]
        if E<75 or not self.pairs:
            return None
        candidates=[]
        for key,v in self.edges.items():
            a,tile,held=key
            nxt,nt,_,p=v
            if held!=inv or nxt!=inv or nt==tile or not self.harm.get(tile,0) or self.harm.get(nt,0):
                continue
            for target in self.tiles.get(tile,()):
                approach=self.point_route(self.pos,target,allow_target=True)
                if approach is None or E<approach[0]+self.runway()+5:
                    continue
                improvement=0.
                for (p0,p1),n in self.pairs.most_common(3):
                    if n<3:
                        continue
                    old=self.point_route(p0,p1)
                    new=self.point_route(p0,p1,{target:nt})
                    if old and new:
                        improvement=max(improvement,old[0]-new[0])
                if improvement>=4 and improvement*4>=approach[0]+1:
                    candidates.append((improvement-approach[0]/4,target,key,approach[1]))
        if not candidates:
            return None
        _,target,key,path=max(candidates)
        self.clear_target=(target,key)
        self.stats['clearance_started']+=1
        self.last_kind='clearance'
        return path[0] if path else key[0]

    def runway(self,planned=0):
        # Empirical duration uncertainty, not a fixed E>70 curiosity switch.
        if not self.recent_cycles:
            return max(12.,planned+8.)
        x=np.array(self.recent_cycles,dtype=float)
        return min(95.,max(planned,float(x.mean()+2*x.std()))+5.)

    def evidential_probe(self,o):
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
                ev=self.evidence[key]
                state,reward,surprise=ev.information()
                mu,sd,lower=ev.reward()
                # Repeat promising uncertain transitions; no one-visit stop.
                verify=(mu>=8 and lower<15 and bool(ev.rewards))
                combine=(inv!=0 and a==5)
                if inv==0 and a==4 and not ev.total:
                    state*=.6
                score=(3*state+.25*reward+2*surprise+1.5*verify+
                       (.6*state if combine else 0.))/(1+.25*cost)
                f=self.model.get(key)
                if f and f.mean<-5:
                    score-=.15*abs(f.mean)
                if score>0:
                    options.append((score,-cost,-a,-tile,key,path))
        if not options:
            return None
        choice=max(options)
        # Commitment to a test while routing, unless another gains much more.
        prior=[x for x in options if x[4]==self.probe_target]
        if prior and prior[0][0]>=.7*choice[0]:
            choice=prior[0]
        _,_,_,_,key,path=choice
        self.probe_target=key if path else None
        self.last_kind='evidential_probe'
        self.stats['probe_ticks']+=1
        if not path:
            self.stats['hypothesis_tests']+=1
            self.stats['repeat_verifications']+=int(self.evidence[key].total>0)
        return path[0] if path else key[0]

    def reserve_wait(self,o,key,value,cost):
        E,inv=o[1:3]
        trigger=self.runway(cost+1)
        candidates=[]
        for a in range(6):
            dst=self.dest(self.pos,a)
            tile=int(self.map[dst])
            if a<4:
                expense=self.cost(tile)
                if not math.isfinite(expense):
                    continue
            else:
                f=self.model.get((a,tile,inv))
                if not f or not f.outcomes or f.mean<-2 or f.outcomes.most_common(1)[0][0]!=(inv,tile):
                    continue
                expense=max(1.,-f.mean)
            route=self.route(dst,key[1],{})
            if route is None:
                continue
            after=self.path_cost(dst,route)
            if E>expense+after+2:
                novelty=(1/math.sqrt(1+self.visits[dst])) if E+value>trigger else 0.
                candidates.append((novelty,-expense,int(a>=4),-a))
        if not candidates:
            return None
        return -max(candidates)[3]

    def full_action(self,o):
        self.now+=1
        self.last_kind='flat'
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
        # Preserve consumable reserves; use estimated mean for capacity,
        # evidence lower bound for qualification.
        reserve=[]
        for k,v in self.reserve_edges(inv):
            route=self.route(self.pos,k[1],{})
            if route is not None:
                value=self.evidence[k].reward()[0]
                reserve.append((self.path_cost(self.pos,route),k,route,value))
        if reserve:
            cost,k,path,value=min(reserve)
            if E<=100-value+cost or E<=cost+self.runway():
                return self.choose_lock((k,),path+(k[0],),'reserve_redeem')
            a=self.reserve_wait(o,k,value,cost)
            if a is not None:
                self.stats['reserve_ticks']+=1
                if self.first_reserve is None:
                    self.first_reserve=self.now
                self.last_kind='reserve_hold'
                return a
            return self.choose_lock((k,),path+(k[0],),'reserve_redeem')
        a=self.clearance(o)
        if a is not None:
            return a
        prod=self.production(o)
        if prod is not None:
            if self.first_feasible is None:
                self.first_feasible=self.now
            if self.repair_since is not None:
                self.repair_latencies.append(self.now-self.repair_since)
                self.repair_since=None
            _,chain,path,duration=prod
            self.stats['production_runway_sum']+=self.runway(duration)
            self.stats['production_runway_n']+=1
            # Produce a reserve when feasible; exploration uses spare runway
            # while holding it, rather than a hard-coded high-energy phase.
            return self.choose_lock(chain,path,'option_produce')
        if self.first_graph is not None and self.repair_since is None:
            self.repair_since=self.now
        a=self.recovery_action(o)
        if a is not None:
            return a
        a=self.evidential_probe(o)
        if a is not None:
            return a
        # A learned high-value chain without a storage prefix may still help.
        best=self.candidates(o)
        if best is not None and best[0]>0:
            _,chain,path=best
            return self.choose_lock(chain,path,'option_start')
        a,_=self.flat(o)
        return a

    def action(self,o):
        if self.unified:
            return self.guard(o,self.full_action(o))
        if self.reach or self.hard_risk:
            self.now+=1
            self.prepare()
            self.last_kind='flat'
            a=self.clearance(o)
            if a is None:
                a=self.recovery_action(o)
            if a is not None:
                return self.guard(o,a)
            self.now-=1
        return self.guard(o,super().action(o))

    def learn(self,a,o,new,reward):
        dst=self.dest(self.pos,a)
        tile=int(self.map[dst])
        key=self.key(a,tile,o[2])
        if a<4 and new[3]>0:
            self.harm[tile]=max(self.harm[tile],float(new[3]))
        if self.unified and a>=4:
            self.evidence[key].update((new[2],int(new[0][2,2])),reward,
                                      censored=not 0<new[1]<100)
        if a>=4:
            if o[2]==0 and new[2]!=0:
                self.last_source=dst
                self.pending_pair=None
            elif o[2]!=0 and new[2]!=0 and o[2]!=new[2] and self.last_source is not None:
                self.pending_pair=(self.last_source,dst)
            elif o[2]!=0 and new[2]==0:
                edge=self.edges.get(key)
                high=reward>=15 or (edge is not None and edge[2]>=15)
                if high:
                    if self.pending_pair:
                        self.pairs[self.pending_pair]+=1
                    if self.last_redemption is not None:
                        self.recent_cycles.append(self.now-self.last_redemption)
                    self.last_redemption=self.now
                self.last_source=None
                self.pending_pair=None
        if self.clear_target and self.last_kind=='clearance' and a>=4:
            target,k=self.clear_target
            if dst==target and int(new[0][2,2])!=k[1]:
                self.stats['clearance_completed']+=1
            else:
                self.stats['clearance_failed']+=1
            self.clear_target=None
        result=super().learn(a,o,new,reward)
        if self.blocked_since is not None and new[2]==0:
            self.return_latencies.append(self.now-self.blocked_since+1)
            self.blocked_since=None
        return result
