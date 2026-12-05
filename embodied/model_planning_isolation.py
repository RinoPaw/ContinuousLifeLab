"""8A: local dynamics source x on-policy TD. Frozen round-seven planner.
Oracle is exact for instantaneous local physics, conditional on a known tile.
Hidden cooldown/regeneration and unknown map cells are not exposed.
Both model sources use the SAME history-based acquisition term (not an
epistemic quantity for the oracle). The oracle is diagnostic, not learned.
"""
import argparse,copy,json,math
from pathlib import Path
from collections import Counter
import numpy as np
import unified_online_experiment as ex
import unified_online_agent as ua
from factorial_survival import ScarcityWorld

ARMS=('L0','L1','O0','O1')
SEEDS=(13,14,15,16,17,18,19,20,21,22)
BASE=ua.UnifiedAgent

class FixedRandom:
    def __init__(self,value): self.value=value
    def random(self): return self.value

def local_kernel(seed):
    """Use the original environment as a one-step counterfactual generator.
    No plant timers or true positions in the experimental world are queried.
    Both raw reward atoms are generated with the environment's random branches.
    """
    w=ScarcityWorld(seed,0)
    w.respawn_food=lambda: None # food unavailable in actual 0% environment
    w.plants.fill(False)
    shape=(ua.KEYS,2)
    rew=np.zeros(shape)
    inv=np.zeros(shape,dtype=np.int8)
    tile=np.zeros(shape,dtype=np.int8)
    for k in range(ua.KEYS):
        a,c,i=int(ua.KEY_A[k]),int(ua.KEY_TILE[k]),int(ua.KEY_INV[k])
        if c<0 or 0<a<4: continue
        for j,u in enumerate((.0,.99)):
            w.grid.fill(0);w.timer.fill(0)
            w.pos=(0,0);w.E=50.;w.inv=i;w.tick=0;w.damage=0
            dest=ua.DEST[0,a]
            w.grid.flat[dest]=c
            w.r=FixedRandom(u)
            o,r,dead,event=w.step(a)
            rew[k,j]=r;inv[k,j]=o[2];tile[k,j]=o[0][2,2]
    return rew,inv,tile

class ProbeAgent(BASE):
    source='L'
    instance=None
    def __init__(self,seed,mask):
        super().__init__(seed,mask)
        self.kernel=local_kernel(seed)
        self.oracle_rng=np.random.default_rng(seed+900001)
        self.probes=[]
        self.predictions=[]
        self.comparisons=[]
        self.last_tables=None
        self.before_map=None
        ProbeAgent.instance=self

    def tables(self):
        R,I,T,B=super().tables()
        if self.source=='O':
            kr,ki,kt=self.kernel
            draw=(self.oracle_rng.random(R.shape)>=.25).astype(np.int8)
            k=np.arange(ua.KEYS)[None,:,None]
            known=(ua.KEY_TILE[None,:,None]>=0)&((ua.KEY_A[None,:,None]==0)|(ua.KEY_A[None,:,None]>=4))
            R=np.where(known,kr[k,draw],R)
            I=np.where(known,ki[k,draw],I)
            T=np.where(known,kt[k,draw],T)
        self.last_tables=(R,I,T)
        return R,I,T,B

    def action(self,o):
        # Counterfactual decisions from the same pre-action state and RNG
        # state, without contaminating the acting agent's learning or RNG.
        other=None
        if self.now%100==0:
            alt=copy.copy(self)
            alt.r=copy.deepcopy(self.r)
            alt.plan_rng=copy.deepcopy(self.plan_rng)
            alt.oracle_rng=copy.deepcopy(self.oracle_rng)
            alt.stats=self.stats.copy()
            alt.source='O' if self.source=='L' else 'L'
            other=BASE.action(alt,o)
        if self.now%20==0:
            maps=np.repeat(self.map[None,:],ua.ITEMS,axis=0)
            f=ua.features(maps,np.full(ua.ITEMS,self.pos),np.arange(ua.ITEMS),np.full(ua.ITEMS,o[1]))
            v=f@self.w
            self.probes.append(dict(t=self.now,E=float(o[1]),actual_inv=int(o[2]),pos=int(self.pos),
                                    delta=(v-v[0]).tolist(),value=v.tolist(),norm=float(np.linalg.norm(self.w))))
        self.last_tables=None
        a=super().action(o)
        if other is not None:
            self.comparisons.append(dict(t=self.now,actual=int(a),alternate=int(other),random=self.last_kind=='random'))
        self.before_map=self.map.copy()
        return a

    def learn(self,a,o,new,reward):
        dst=int(ua.DEST[self.pos,a])
        tile=int(self.map[dst])
        k=int(ua.keys(a,tile,o[2]))
        if self.last_tables is not None:
            R,I,T=self.last_tables
            pred=np.clip(float(o[1])+R[0,k],0,100)-float(o[1])
            mismatch=(I[0,k]!=new[2])|(T[0,k]!=new[0][2,2])
            self.predictions.append(dict(t=self.now,known=tile>=0,
                reward_error=float(abs(pred.mean()-reward)),
                sampled_mae=float(np.mean(abs(pred-reward))),
                state_error=float(mismatch.mean())))
        oldpos=self.pos
        super().learn(a,o,new,reward)
        # Separate movement from event labels; map changes include sensed
        # regeneration and discovery, not only action-caused effects.
        self.stats['moved']+=int(oldpos!=self.pos)
        self.stats['inventory_changed']+=int(o[2]!=new[2])
        self.stats['observed_map_changed']+=int(np.any(self.before_map!=self.map))
        self.stats['position_inventory_or_map_changed']+=int(oldpos!=self.pos or o[2]!=new[2] or np.any(self.before_map!=self.map))
        self.stats['static_interaction']+=int(a>=4 and o[2]==new[2] and np.array_equal(self.before_map,self.map))

def run(seed,arm,steps=4800):
    ProbeAgent.source=arm[0]
    ex.UnifiedAgent=ProbeAgent
    try:
        q=ex.run(seed,'U7' if arm[1]=='1' else 'U5',steps,trace=True)
        b=ProbeAgent.instance
        q['arm']=arm
        q['split']='diagnostic' if seed<=17 else 'holdout'
        q['anonymous_ids']=ScarcityWorld(seed,0).ids # evaluation only
        q['value_probes']=b.probes
        q['predictions']=b.predictions
        q['counterfactual_actions']=b.comparisons
        q['source']=arm[0]
        q['td']=arm[1]=='1'
        return q
    finally:
        ex.UnifiedAgent=BASE
        ProbeAgent.instance=None

def selftest():
    for seed in (13,18):
        w=ScarcityWorld(seed,0)
        R,I,T=local_kernel(seed)
        ids=w.ids
        key=lambda a,c,i:int(ua.keys(a,c,i))
        k=key(5,ids['plant'],0)
        assert np.all(R[k]==-1) and np.all(I[k]==ids['raw']) and np.all(T[k]==0)
        k=key(5,ids['material'],ids['raw'])
        assert np.all(I[k]==ids['cooked']) and np.all(T[k]==ids['material'])
        k=key(4,0,ids['raw'])
        assert list(R[k])==[-7,3] and np.all(I[k]==0)
        assert np.all(R[key(4,0,ids['cooked'])]==24)
        assert np.all(R[key(0,ids['hazard'],0)]==-16)
    for arm in ARMS:
        q=run(13,arm,80)
        assert len(q['trace'])==80 and len(q['value_probes'])==4
        assert q['state_observations']==80
        if arm.startswith('L'):
            ref=ex.run(13,'U7' if arm=='L1' else 'U5',80,trace=True)
            assert q['trace']==ref['trace'],arm
    print('PASS local physical kernel, four-arm smoke, probe noninterference and learned-baseline parity')

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--selftest',action='store_true')
    p.add_argument('--arm',choices=ARMS)
    p.add_argument('--seed',type=int)
    p.add_argument('--steps',type=int,default=4800)
    p.add_argument('--out',default='results')
    a=p.parse_args()
    if a.selftest: selftest();return
    if a.arm is None or a.seed is None: p.error('--arm and --seed required')
    out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    target=out/f'{a.arm}_s{a.seed}_t{a.steps}.json'
    if target.exists():
        q=json.loads(target.read_text())
        assert q['steps']==a.steps and q['seed']==a.seed and q['arm']==a.arm and len(q['trace'])==a.steps
    else:
        q=run(a.seed,a.arm,a.steps)
        tmp=target.with_suffix('.tmp')
        tmp.write_text(json.dumps(q,allow_nan=False),encoding='utf-8')
        tmp.replace(target)
    print(json.dumps({k:v for k,v in q.items() if k not in ('trace','value_probes','predictions','counterfactual_actions')},allow_nan=False),flush=True)

if __name__=='__main__':main()
