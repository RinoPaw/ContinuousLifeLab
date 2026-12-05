"""Unified online learner: no skills, safety gates, capital rules or energy modes.

All eight arms share local Bayesian dynamics, map features, particle beam MPC
and fixed epsilon. Only the objective, TD terminal value and information bonus
are toggled. All reward magnitudes are normalized by (1-gamma); death costs 1.
"""
import math
from collections import defaultdict, Counter
import numpy as np
from survival_env import N, DIRS
from unified_posterior import Posterior

GAMMA=.995
LAMBDA=.995
LR=.003
EPSILON=.05
HORIZON=4
WIDTH=8
PARTICLES=5
INFO_SCALE=.005
ALPHA=3.
S=N*N
TILES=8 # unknown -1, empty 0, anonymous symbols 1..6
ITEMS=7
COORD=np.array([(i,j) for i in range(N) for j in range(N)])
DIST=np.abs(COORD[:,None]-COORD[None,:])
DIST=np.minimum(DIST,N-DIST).sum(-1)
DEST=np.array([((COORD[:,0]+d[0])%N)*N+(COORD[:,1]+d[1])%N
               for d in (*DIRS,(0,0),(0,0))]).T
VIEW=np.array([((COORD[:,0,None]+i)%N)*N+(COORD[:,1,None]+j)%N
              for i in range(-2,3) for j in range(-2,3)]).T.reshape(S,25)
KEYS=6*TILES*ITEMS
KEY_A=np.repeat(np.arange(6),TILES*ITEMS)
KEY_TILE=np.tile(np.repeat(np.arange(-1,7),ITEMS),6)
KEY_INV=np.tile(np.arange(ITEMS),6*TILES)
# Movement actions are known compass primitives, but no resource semantics.
def keys(a,tile,inv):
    return (np.where(a<4,0,a)*TILES+(tile+1))*ITEMS+inv


def utility(e,concave):
    x=np.clip(np.asarray(e)/100.,0.,1.)
    return -np.expm1(-ALPHA*x)/(-math.expm1(-ALPHA)) if concave else x


def features(maps,pos,inv,energy):
    """Same anonymous basis in every arm; includes symbol/holding interactions.
    Map edits of simulated actions enter both inventory and distance features.
    No item-identity or known optimal-value information is supplied.
    """
    maps=np.asarray(maps)
    pos=np.asarray(pos)
    inv=np.asarray(inv)
    e=np.asarray(energy)/100.
    one=np.eye(ITEMS)[inv]
    counts=[]
    distances=[]
    d=DIST[pos]
    for c in range(1,7):
        matched=maps==c
        counts.append(np.log1p(matched.sum(-1))/math.log1p(S))
        distances.append(1-np.min(np.where(matched,d, N),axis=-1)/N)
    base=np.stack([*counts,*distances],axis=-1)
    cross=(one[..., :,None]*base[...,None,:]).reshape((*inv.shape,-1))
    result=np.concatenate([np.ones_like(e)[...,None],e[...,None],(e*e)[...,None],
                           one,base,cross,(e[...,None]*one)],axis=-1)
    # Bounded, shared scale for long accumulating traces.
    return result/math.sqrt(result.shape[-1])


class UnifiedAgent:
    def __init__(self,seed,mask):
        self.mask=mask
        self.concave=bool(mask&4)
        self.td=bool(mask&2)
        self.epistemic=bool(mask&1)
        self.map=np.full(S,-1,dtype=np.int8)
        self.pos=0
        self.post={}
        self.r=np.random.default_rng(seed+500001)
        self.plan_rng=np.random.default_rng(seed+700001)
        self.now=0
        self.stats=Counter()
        self.w=np.zeros(features(self.map,0,0,100).shape[-1])
        self.z=np.zeros_like(self.w)
        self.first_graph=None # no explicit skill graph in this architecture
        self.first_selected=None
        self.first_completed=None
        self.first_reserve=None
        self.last_kind='unified'
        self.abs_td=0.
        self.max_weight_norm=0.

    def observe(self,o,reset=False):
        if reset:
            self.pos=0
            self.z.fill(0.)
        self.map[VIEW[self.pos]]=o[0].reshape(-1)

    def tables(self):
        """Common random numbers across beam candidates within each depth.
        Distinct draws by particle, state/action key and depth. This is a
        posterior-predictive approximation, not coherent sampled worlds.
        """
        rng=self.plan_rng
        shape=(HORIZON,KEYS,PARTICLES)
        default=Posterior()
        mu,k,a,b=default.parameters()
        rewards=mu+math.sqrt(b*(k+1)/(a*k))*rng.standard_t(2*a,shape)
        ni=np.broadcast_to(KEY_INV[None,:,None],shape).copy().astype(np.int8)
        nt=np.broadcast_to(KEY_TILE[None,:,None],shape).copy().astype(np.int8)
        info=np.full(KEYS,default.information())
        for key,p in self.post.items():
            rewards[:,key,:]=p.sample_reward(rng,HORIZON*PARTICLES).reshape(HORIZON,PARTICLES)
            outcomes=p.outcome_sample(rng,(int(KEY_INV[key]),int(KEY_TILE[key])),HORIZON*PARTICLES)
            ni[:,key,:]=np.array([x[0] for x in outcomes]).reshape(HORIZON,PARTICLES)
            nt[:,key,:]=np.array([x[1] for x in outcomes]).reshape(HORIZON,PARTICLES)
            info[key]=p.information()
            # Censored observations are informative but excluded from reward
            # fitting. Discount acquisition by effective total experience to
            # avoid a permanent curiosity floor at the energy cap.
            info[key]*=(1+p.rn)/(1+p.n)
        return np.clip(rewards,-100,100),ni,nt,info

    def action(self,o):
        self.now+=1
        self.last_kind='unified'
        # Matched stochastic exploration independent of epistemic toggle.
        if self.r.random()<EPSILON:
            self.stats['random']+=1
            self.last_kind='random'
            return int(self.r.integers(6))
        self.stats['planned']+=1
        rewards,ni,nt,info=self.tables()
        P=PARTICLES
        maps=np.repeat(self.map[None,None,:],P,axis=1)
        pos=np.full((1,P),self.pos,dtype=np.int16)
        inv=np.full((1,P),o[2],dtype=np.int8)
        E=np.full((1,P),o[1],dtype=float)
        alive=np.ones((1,P),bool)
        score=np.zeros((1,P))
        seen=np.zeros((1,P,KEYS),dtype=bool)
        observed=maps!=-1
        first=np.zeros(1,dtype=int)
        gate=INFO_SCALE/(1+math.exp(-(o[1]-50)/12)) if self.epistemic else 0.
        beta=-math.expm1(-self.now/200.) if self.td else 0.
        pi=np.arange(P)[None,:]
        for depth in range(HORIZON):
            n=len(first)
            parent=np.repeat(np.arange(n),6)
            act=np.tile(np.arange(6),n)
            M=maps[parent].copy()
            Q=DEST[pos[parent],act[:,None]]
            I=inv[parent]
            U=E[parent]
            A=alive[parent]
            oldtile=np.take_along_axis(M,Q[...,None],axis=-1)[...,0]
            K=keys(act[:,None],oldtile,I)
            R=rewards[depth,K,pi]
            newI=ni[depth,K,pi]
            newT=nt[depth,K,pi]
            newE=np.clip(U+R,0,100)
            newE=np.where(A,newE,U)
            live=A&(newE>0)
            newI=np.where(A,newI,I)
            np.put_along_axis(M,Q[...,None],np.where(A,newT,oldtile)[...,None],axis=-1)
            # Known motion is deterministic; after death keep pose unchanged.
            Q=np.where(A,Q,pos[parent])
            step=(1-GAMMA)*utility(newE,self.concave)*A-(A&~live)
            seen2=seen[parent].copy()
            prior=np.take_along_axis(seen2,K[...,None],axis=-1)[...,0]
            bonus=info[K]*(~prior)*A
            np.put_along_axis(seen2,K[...,None],True,axis=-1)
            obs2=observed[parent].copy()
            view=VIEW[Q]
            unseen=~np.take_along_axis(obs2,view,axis=-1)
            bonus+=unseen.sum(-1)*.04*A
            np.put_along_axis(obs2,view,True,axis=-1)
            total=score[parent]+GAMMA**depth*(step+gate*bonus)
            value=np.zeros_like(total)
            if self.td:
                value=(features(M,Q,newI,newE)@self.w)*live
            rank=np.mean(total+beta*GAMMA**(depth+1)*value,axis=1)
            # Avoid arbitrary action-index ties, using seeded infinitesimal jitter.
            rank+=self.plan_rng.uniform(0,1e-10,len(rank))
            selected=np.argsort(-rank,kind='stable')[:WIDTH]
            first=(act if depth==0 else first[parent])[selected]
            maps,pos,inv,E,alive,score,seen,observed=(x[selected] for x in
                    (M,Q,newI,newE,live,total,seen2,obs2))
        return int(first[0])

    def learn(self,a,o,new,reward):
        before=features(self.map,self.pos,o[2],o[1])
        dst=int(DEST[self.pos,a])
        tile=int(self.map[dst])
        key=int(keys(a,tile,o[2]))
        p=self.post.setdefault(key,Posterior())
        p.update((int(new[2]),int(new[0][2,2])),float(reward),o[1],new[1])
        self.pos=dst
        self.observe(new)
        if not self.td:
            return
        dead=new[1]<=0
        after=features(self.map,self.pos,new[2],new[1])
        r=(1-GAMMA)*float(utility(new[1],self.concave))-float(dead)
        delta=r+(0. if dead else GAMMA*float(self.w@after))-float(self.w@before)
        self.z=GAMMA*LAMBDA*self.z+before
        self.w+=LR*delta*self.z
        self.abs_td+=abs(delta)
        norm=float(np.linalg.norm(self.w))
        self.max_weight_norm=max(self.max_weight_norm,norm)
        if not np.isfinite(norm):
            raise FloatingPointError('non-finite TD weights')
        if dead:
            self.z.fill(0.)


def selftest():
    from unified_posterior import selftest as posterior_test
    posterior_test()
    assert abs(utility(0,True))<1e-12 and abs(utility(100,True)-1)<1e-12
    assert utility(40,True)-utility(20,True)>utility(100,True)-utility(80,True)
    from factorial_survival import ScarcityWorld
    w=ScarcityWorld(3,0)
    for mask in range(8):
        b=UnifiedAgent(3,mask)
        o=w.observation()
        b.observe(o,True)
        for _ in range(4):
            a=b.action(o)
            assert 0<=a<6
            new,r,dead,_=w.step(a)
            b.learn(a,o,new,r)
            o=new
            if dead:
                o=w.reset_body()
                b.observe(o,True)
        assert np.isfinite(b.w).all()
        # Terminal boundary must not learn free reset energy.
        if b.td:
            b.observe(o,True)
            assert not b.z.any()
    m=np.zeros(S,dtype=np.int8)
    m[4]=3
    f=features(m,0,2,70)
    m[4]=0
    assert np.any(f!=features(m,0,2,70))
    print('PASS utility normalization, eight-arm MPC smoke, map edits and trace reset')
