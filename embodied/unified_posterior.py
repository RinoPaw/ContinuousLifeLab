"""Round seven: stationary Bayesian anonymous local dynamics.

No semantic IDs or task-specific action rules. An unobserved categorical
outcome has a small residual prior mass represented by a no-change prediction.
Energy observations at the body bounds are recorded as censored intervals and
are excluded from the conjugate update; this is a deliberate approximation,
not an exact censored-data posterior. Model predictions include aleatoric
reward uncertainty. Information bonus uses epistemic quantities only.
"""
import math
from collections import Counter
import numpy as np


class Posterior:
    def __init__(self):
        self.counts=Counter()
        self.n=0
        self.rn=0
        self.mean=0.
        self.m2=0.
        self.lower_censored=0
        self.upper_censored=0

    def update(self,outcome,reward,old_energy,new_energy):
        self.n+=1
        self.counts[outcome]+=1
        if new_energy<=0:
            self.lower_censored+=1
            return
        if new_energy>=100:
            self.upper_censored+=1
            return
        self.rn+=1
        d=reward-self.mean
        self.mean+=d/self.rn
        self.m2+=d*(reward-self.mean)

    def parameters(self):
        k0,mu0,a0,b0=.25,-1.,2.,4.
        n=self.rn
        k=k0+n
        mu=(k0*mu0+n*self.mean)/k
        a=a0+n/2
        b=b0+.5*self.m2+k0*n*(self.mean-mu0)**2/(2*k)
        return mu,k,a,b

    def variance(self):
        mu,k,a,b=self.parameters()
        alea=b/(a-1)
        return alea,alea/k

    def sample_reward(self,rng,size):
        mu,k,a,b=self.parameters()
        return mu+math.sqrt(b*(k+1)/(a*k))*rng.standard_t(2*a,size)

    def outcome_sample(self,rng,default,size):
        outcomes=list(self.counts)
        if not outcomes:
            return [default]*size
        counts=[self.counts[o]+.5 for o in outcomes]
        outcomes.append(default)
        counts.append(.5)
        p=np.array(counts)/sum(counts)
        ix=rng.choice(len(outcomes),size=size,p=p)
        return [outcomes[i] for i in ix]

    def information(self):
        # Predictive mutual information for a categorical distribution with
        # fixed observed support plus a novel bucket. Digamma recurrence.
        def psi(x):
            y=0.
            while x<8:
                y-=1/x
                x+=1
            z=1/x
            return y+math.log(x)-.5*z-z*z/12+z**4/120-z**6/252
        counts=[n+.5 for n in self.counts.values()]+[.5]
        if not self.counts:
            counts.append(.5)
        A=sum(counts)
        p=[x/A for x in counts]
        mi=-sum(v*math.log(v) for v in p)-psi(A+1)+sum(v*psi(c+1) for v,c in zip(p,counts))
        _,k,_,_=self.parameters()
        # Approximate information gain about reward mean conditional on variance.
        return max(0.,mi)+.5*math.log1p(1/k)


def selftest():
    p=Posterior()
    initial=p.information()
    for i in range(400):
        p.update((1,0),3 if i%4 else -7,50,53 if i%4 else 43)
    alea,epi=p.variance()
    assert abs(p.mean-.5)<1e-10
    assert 18<alea<20 and epi<.1
    assert p.information()<initial/50
    p.update((0,0),1,99,100)
    p.update((0,0),-1,1,0)
    assert p.rn==400 and p.n==402
    print('PASS posterior variance decomposition, declining information and censoring')
