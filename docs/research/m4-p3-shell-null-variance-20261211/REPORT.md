# P3 shell-conditioned spatial null: exact variance — 2026-12-11

Scope: independent local combinatorial calculation of a static binary occupancy statistic; no V1 dynamics, P3 pilot execution, deployment, blocked source extraction or retry, native changes, formal seeds or protocol modification. Single-agent derivation and arithmetic verification. Follow-up to [conditional mean review](../m4-p3-observation-interpretation-20261211/REPORT.md). No independent reviewer.

## Question and exact result

A single shell permutation has its own conditional noise. Can it be quantified without confusing snapshots with independent trajectories? For a fixed open square lattice, let K=sum_e X_e, where X_e indicates both endpoints of undirected nearest-neighbor edge e are occupied by material. Let n_s,m_s be the site and occupied-material counts of shell s. For any distinct site set U, write r_s(U)=|U intersect shell s|. Independent uniform within-shell permutations give

    p(U) = product_s binom(m_s,r_s(U))/binom(n_s,r_s(U)).

A factor is zero if r_s>m_s. This follows from uniform sampling without replacement independently in each shell. Thus

    E[K] = sum_e p(e)
    E[K^2] = E[K] + 2 sum_{e<f} p(e union f)
    Var[K] = E[K^2] - E[K]^2.

The union is essential: adjacent edges sharing a vertex require only three occupied vertices, not four. Even disjoint edges in a shared shell are dependent under fixed counts. The exact formula includes both effects; treating edges as independent Bernoulli trials does not.

Given one observed configuration x and its counts, K(x)-K(shuffle(x)) has conditional mean K(x)-E[K|counts] and conditional variance Var[K|counts]. This quantifies only the auxiliary randomization noise at that fixed observation; it is not the uncertainty of a trajectory mean or a causal effect. For constant K under the conditional null the variance is zero and a standardized residual is undefined. No automatic significance threshold or Gaussian approximation follows from this calculation.

## Executed checks

Python standard-library exact rational arithmetic. Independently enumerate all 65,536 binary maps on L=4, group by outer/inner shell material count, and accumulate K and K^2 directly. All 65 strata agree exactly with both formulas. Then evaluate the exact moments at uniform per-shell fractions 1/4,1/2,3/4 for the frozen pilot sizes, using geometry only (hypothetical counts, not observed occupancy).

| L | fraction | mean K | variance K | SD K |
|---:|---:|---:|---:|---:|
|8|.25|6.153641680|3.739873153|1.933875165|
|8|.50|26.871522240|7.318657976|2.705301827|
|8|.75|62.153641680|4.073206486|2.018218642|
|16|.25|28.387069635|16.596634199|4.073896685|
|16|.50|117.849426180|30.541288203|5.526417303|
|16|.75|268.387069635|16.952566403|4.117349439|

At half occupancy the L8 and L16 means are 151636/5643 and 1003864174232/8518193145; variances 233051312/31843449 and 2216064096978979057256/72559614455524991025. All seven calculation groups (L4 exhaustive + six hypothetical larger count patterns) completed. No physical simulation or measurement. No independent review.

## Reproducible static calculation

Python 3 standard library; no project inputs or simulator. The following is the executed calculation (formatting only).

```python
import itertools, collections, math
from fractions import Fraction as F

def geom(L):
    s=[min(i,j,L-1-i,L-1-j) for i in range(L) for j in range(L)]
    e=[(i*L+j,(i+di)*L+j+dj) for i in range(L) for j in range(L)
       for di,dj in [(1,0),(0,1)] if i+di<L and j+dj<L]
    n=tuple(s.count(k) for k in range(L//2))
    def pattern(vertices):
        return tuple(sum(s[v]==k for v in vertices) for k in range(len(n)))
    a=collections.Counter(pattern(e0) for e0 in e)
    b=collections.Counter(pattern(set(e0+e1)) for e0,e1 in itertools.combinations(e,2))
    def moments(m):
        def p(r):
            v=F(1)
            for N,M,R in zip(n,m,r):
                if R>M: return F(0)
                v*=F(math.comb(M,R),math.comb(N,R))
            return v
        mu=sum((v*p(r) for r,v in a.items()),F(0))
        second=mu+2*sum((v*p(r) for r,v in b.items()),F(0))
        return mu,second-mu**2
    return s,e,n,moments

s,e,n,mom=geom(4)
stats=collections.defaultdict(lambda:[0,0,0])
for x in range(1<<16):
    m=tuple(sum((x>>v)&1 for v in range(16) if s[v]==k) for k in range(2))
    K=sum(((x>>u)&1)*((x>>v)&1) for u,v in e)
    r=stats[m];r[0]+=1;r[1]+=K;r[2]+=K*K
for m,(N,S,S2) in stats.items():
    assert mom(m)==(F(S,N),F(S2,N)-F(S,N)**2)
print('L4 exact all 65536 binary occupancy maps; strata',len(stats),'all moments match')
for L in [8,16]:
    s,e,n,mom=geom(L)
    for p in [F(1,4),F(1,2),F(3,4)]:
        m=tuple(round(p*N) for N in n)
        a,v=mom(m)
        print(L,str(p),m,'mean',float(a),'variance',float(v),
              'sd',math.sqrt(v),'mean exact',a,'var exact',v)
```

## Interpretation and decision

The conditional null remains a test of spatial exchangeability, not of life or active organization. Equilibrium interactions, congestion and imposed gradients are alternative explanations for geometry. No P3 milestone advancement. The static calculation supplies exact noise scales for the existing geometric interpretation, not a replacement experimental protocol or evidence from the blocked pilot. Formal seeds remain frozen. The four paired trajectory seeds remain the experimental replication units; time dependence and multiple comparisons would still require separate treatment. Do not extrapolate these variance results to largest-component size or directional strong contacts.
