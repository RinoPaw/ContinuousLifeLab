"""Online evidence for anonymous transitions.

Dirichlet categorical posterior with a novel-outcome bucket; normal-inverse-
gamma reward posterior for *uncensored* experienced energy changes. Recent
windows permit evidence to change; no semantic event or latent identity input.
The normal approximation to the posterior mean lower bound is deliberately
reported as approximate, not an exact Student-t credible interval.
"""
from collections import Counter, deque
import math

ALPHA0=.5
MU0=-1.
KAPPA0=.25
A0=2.
B0=4.
Z=1.64


def digamma(x):
    # Stable recurrence and asymptotic expansion, no scipy dependency.
    y=0.
    while x<8:
        y-=1/x
        x+=1
    z=1/x
    return y+math.log(x)-.5*z-z*z/12+z**4/120-z**6/252


class Evidence:
    def __init__(self):
        self.outcomes=deque(maxlen=32)
        self.rewards=deque(maxlen=32)
        self.total=0
        self.surprise=0.

    def update(self,outcome,reward,censored=False):
        counts=Counter(self.outcomes)
        prediction=counts.most_common(1)[0][0] if counts else None
        residual=float(prediction is not None and prediction!=outcome)
        if self.rewards and not censored:
            m,sd,lo=self.reward()
            residual=max(residual,min(1.,abs(reward-m)/(5+sd)))
        self.surprise=.85*self.surprise+.15*residual
        self.outcomes.append(outcome)
        if not censored:
            self.rewards.append(float(reward))
        self.total+=1

    def modal(self):
        counts=Counter(self.outcomes)
        if not counts:
            return None,0.
        outcome,n=counts.most_common(1)[0]
        mass=len(self.outcomes)+ALPHA0*(len(counts)+1)
        return outcome,(n+ALPHA0)/mass

    def reward(self):
        n=len(self.rewards)
        k=KAPPA0+n
        mean=sum(self.rewards)/n if n else MU0
        ss=sum((x-mean)**2 for x in self.rewards)
        mu=(KAPPA0*MU0+n*mean)/k
        a=A0+n/2
        b=B0+.5*ss+KAPPA0*n*(mean-MU0)**2/(2*k)
        sd=math.sqrt(b/((a-1)*k))
        return mu,sd,mu-Z*sd

    def information(self):
        # I(theta; next categorical outcome) in nats under Dirichlet model.
        counts=Counter(self.outcomes)
        alpha=[n+ALPHA0 for n in counts.values()]+[ALPHA0]
        if not counts:
            alpha.append(ALPHA0)
        total=sum(alpha)
        prob=[x/total for x in alpha]
        h=-sum(p*math.log(p) for p in prob)
        expected=digamma(total+1)-sum(p*digamma(a+1) for p,a in zip(prob,alpha))
        state=max(0.,h-expected)
        _,sd,_=self.reward()
        k=KAPPA0+len(self.rewards)
        reward=sd*(1-math.sqrt(k/(k+1)))
        # Recent surprising outcomes renew the acquisition incentive.
        return state,reward,self.surprise


def selftest():
    e=Evidence()
    before=e.information()
    for _ in range(8):
        e.update((3,0),24)
    assert e.modal()[0]==(3,0)
    assert e.reward()[2]>15
    assert e.information()[0]<before[0]
    old=e.information()[2]
    e.update((2,0),-13)
    assert e.information()[2]>old
    n=len(e.rewards)
    e.update((3,0),0,True)
    assert len(e.rewards)==n
    print('PASS Dirichlet information, NIG reward, censoring and renewed surprise')
