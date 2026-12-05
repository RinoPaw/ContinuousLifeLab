"""8B: frozen O0 planner, horizon x beam width x exact state deduplication.
Only search capacity and duplicate handling change. Semantic event probes
are diagnostic only. The oracle is local, not a full world simulator.
"""
import argparse,json,math,time
from pathlib import Path
import numpy as np
import unified_online_agent as ua
import unified_online_experiment as ex
import model_planning_isolation as iso

BASE=ua.UnifiedAgent
SEEDS=(13,14,15,16,17)
CONFIGS=tuple((h,w,d) for h in (4,8,12) for w in (8,32) for d in (False,True))
def name(h,w,d):return f'H{h}W{w}D{int(d)}'

def select(rank,width,dedup,*state):
    ordered=np.argsort(-rank,kind='stable')
    if not dedup:return ordered[:width]
    # At the SAME depth, all future draws are shared by key and particle.
    # Retain identical per-particle states AND acquisition histories only.
    # For equal future states a larger accumulated expected score dominates.
    keep=[]; seen=set()
    for j in ordered:
        key=tuple(x[j].tobytes() for x in state)
        if key in seen:continue
        seen.add(key);keep.append(j)
        if len(keep)==width:break
    return np.asarray(keep,dtype=int)

class SearchAgent(iso.ProbeAgent):
    source='O'
    instance=None
    config=(4,8,False)
    def __init__(self,seed,mask):
        super().__init__(seed,mask)
        self.h,self.width,self.dedup=self.config
        self.search_probes=[]
        self.previous_plan=None
        self.previous_tick=None
        self.total_plan_seconds=0.
        self.production_ids=iso.ScarcityWorld(seed,0).ids # evaluator only
        SearchAgent.instance=self

    def action(self,o):
        self.now+=1
        self.last_kind='unified'
        self.last_tables=None
        self.before_map=self.map.copy()
        if self.r.random()<ua.EPSILON:
            self.stats['random']+=1;self.last_kind='random'
            self.previous_plan=None
            return int(self.r.integers(6))
        self.stats['planned']+=1
        begin=time.perf_counter()
        rewards,ni,nt,info=self.tables()
        P=ua.PARTICLES
        maps=np.repeat(self.map[None,None,:],P,axis=1)
        pos=np.full((1,P),self.pos,dtype=np.int16)
        inv=np.full((1,P),o[2],dtype=np.int8)
        E=np.full((1,P),o[1],dtype=float)
        alive=np.ones((1,P),bool)
        score=np.zeros((1,P))
        seen=np.zeros((1,P,ua.KEYS),dtype=bool)
        observed=maps!=-1
        first=np.zeros(1,dtype=int)
        plans=np.empty((1,0),dtype=np.int8)
        gate=ua.INFO_SCALE/(1+math.exp(-(o[1]-50)/12)) if self.epistemic else 0.
        assert not self.td
        pi=np.arange(P)[None,:]
        probe=self.now%50==1
        depths=[]
        for depth in range(self.h):
            n=len(first);parent=np.repeat(np.arange(n),6);act=np.tile(np.arange(6),n)
            M=maps[parent].copy()
            Q=ua.DEST[pos[parent],act[:,None]]
            I=inv[parent];U=E[parent];A=alive[parent]
            oldtile=np.take_along_axis(M,Q[...,None],axis=-1)[...,0]
            K=ua.keys(act[:,None],oldtile,I)
            R=rewards[depth,K,pi]
            newI=ni[depth,K,pi];newT=nt[depth,K,pi]
            newE=np.clip(U+R,0,100);newE=np.where(A,newE,U)
            live=A&(newE>0);newI=np.where(A,newI,I)
            np.put_along_axis(M,Q[...,None],np.where(A,newT,oldtile)[...,None],axis=-1)
            Q=np.where(A,Q,pos[parent])
            step=(1-ua.GAMMA)*ua.utility(newE,self.concave)*A-(A&~live)
            seen2=seen[parent].copy()
            prior=np.take_along_axis(seen2,K[...,None],axis=-1)[...,0]
            bonus=info[K]*(~prior)*A
            np.put_along_axis(seen2,K[...,None],True,axis=-1)
            obs2=observed[parent].copy();view=ua.VIEW[Q]
            unseen=~np.take_along_axis(obs2,view,axis=-1)
            bonus+=unseen.sum(-1)*.04*A
            np.put_along_axis(obs2,view,True,axis=-1)
            total=score[parent]+ua.GAMMA**depth*(step+gate*bonus)
            rank=np.mean(total,axis=1)
            rank+=self.plan_rng.uniform(0,1e-10,len(rank))
            selected=select(rank,self.width,self.dedup,M,Q,newI,newE,live,seen2,obs2)
            first=(act if depth==0 else first[parent])[selected]
            plans=np.concatenate((plans[parent],act[:,None].astype(np.int8)),axis=1)[selected]
            self.stats['expanded']+=len(rank)
            self.stats['retained']+=len(selected)
            if probe:
                raw=self.production_ids['raw'];cooked=self.production_ids['cooked']
                process=np.any(A&(I==raw)&(newI==cooked),axis=1)
                consume=np.any(A&(I==cooked)&(newI==0)&(R>0),axis=1)
                # Counts describe generated local transitions, not a proof that
                # an entire future production route existed and was pruned.
                depths.append(dict(depth=depth+1,candidates=len(rank),retained=len(selected),
                    process_candidates=int(process.sum()),process_retained=int(process[selected].sum()),
                    consume_candidates=int(consume.sum()),consume_retained=int(consume[selected].sum()),
                    unique_first_actions=int(len(set(first.tolist()))),best=float(rank[selected[0]])))
            maps,pos,inv,E,alive,score,seen,observed=(x[selected] for x in (M,Q,newI,newE,live,total,seen2,obs2))
        plan=plans[0].tolist();a=int(first[0])
        if self.previous_plan is not None and self.previous_tick==self.now-1:
            self.stats['replan_comparisons']+=1
            self.stats['replan_agreement']+=int(self.previous_plan[1]==a)
        self.previous_plan=plan;self.previous_tick=self.now
        self.total_plan_seconds+=time.perf_counter()-begin
        if probe:self.search_probes.append(dict(t=self.now,energy=float(o[1]),inv=int(o[2]),plan=plan,depths=depths))
        return a

    def observe(self,o,reset=False):
        super().observe(o,reset)
        if reset:self.previous_plan=None

def run(seed,h,w,d,steps=4800):
    prev=ua.HORIZON;ua.HORIZON=h
    SearchAgent.config=(h,w,d);ex.UnifiedAgent=SearchAgent
    try:
        q=ex.run(seed,'U5',steps,trace=True)
        b=SearchAgent.instance
        q.update(arm=name(h,w,d),horizon=h,width=w,dedup=d,
                 split='diagnostic',search_probes=b.search_probes,
                 total_plan_seconds=b.total_plan_seconds,
                 mean_plan_ms=1000*b.total_plan_seconds/max(1,b.stats['planned']),
                 predictions=b.predictions)
        return q
    finally:
        ua.HORIZON=prev;ex.UnifiedAgent=BASE;SearchAgent.instance=None;iso.ProbeAgent.instance=None

def selftest():
    rank=np.array([1.,4.,3.,2.]);s=np.array([[0],[0],[1],[2]],dtype=np.int8)
    assert select(rank,3,True,s).tolist()==[1,2,3]
    hist=np.array([[0],[1],[0],[0]],dtype=np.int8)
    assert select(rank,4,True,s,hist).tolist()==[1,2,3,0]
    old=iso.run(13,'O0',100)
    for h,w,d in CONFIGS:
        q=run(13,h,w,d,100)
        assert len(q['trace'])==100 and q['state_observations']==100
        assert q['stats']['expanded']>=q['stats']['retained']>0
        if (h,w,d)==(4,8,False):assert q['trace']==old['trace'], 'frozen O0 parity'
    print('PASS exact duplicate selection, acquisition history separation, twelve-arm smoke, frozen O0 trace parity')

def main():
    p=argparse.ArgumentParser();p.add_argument('--selftest',action='store_true')
    p.add_argument('--seed',type=int);p.add_argument('--horizon',type=int,choices=(4,8,12))
    p.add_argument('--width',type=int,choices=(8,32));p.add_argument('--dedup',type=int,choices=(0,1))
    p.add_argument('--steps',type=int,default=4800);p.add_argument('--out',default='results')
    a=p.parse_args()
    if a.selftest:selftest();return
    if None in (a.seed,a.horizon,a.width,a.dedup):p.error('all factors and seed required')
    out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    arm=name(a.horizon,a.width,a.dedup);target=out/f'{arm}_s{a.seed}_t{a.steps}.json'
    if target.exists():q=json.loads(target.read_text())
    else:
        q=run(a.seed,a.horizon,a.width,bool(a.dedup),a.steps)
        tmp=target.with_suffix('.tmp');tmp.write_text(json.dumps(q,allow_nan=False),encoding='utf-8');tmp.replace(target)
    assert q['seed']==a.seed and q['arm']==arm and q['steps']==a.steps and len(q['trace'])==a.steps
    print(json.dumps({k:v for k,v in q.items() if k not in ('trace','search_probes','predictions')},allow_nan=False),flush=True)

if __name__=='__main__':main()
