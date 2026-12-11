from collections import Counter,defaultdict
from itertools import combinations,product
from fractions import Fraction as F
from math import comb, factorial, sqrt

def geom(L):
    s=[min(i,j,L-1-i,L-1-j) for i in range(L) for j in range(L)]
    n=tuple(s.count(k) for k in range(max(s)+1))
    e=[(i*L+j,(i+di)*L+j+dj) for i in range(L) for j in range(L) for di,dj in ((1,0),(0,1)) if i+di<L and j+dj<L]
    return s,n,e

def binary(L):
    s,n,e=geom(L)
    def pat(vs):return tuple(sum(s[v]==k for v in vs) for k in range(len(n)))
    a=Counter(pat(u) for u in e);b=Counter(pat(set(u+v)) for u,v in combinations(e,2))
    def moments(m):
        def p(r):
            x=F(1)
            for N,M,R in zip(n,m,r):
                if R>M:return F(0)
                x*=F(comb(M,R),comb(N,R))
            return x
        mu=sum((v*p(r) for r,v in a.items()),F(0));return mu,mu+2*sum((v*p(r) for r,v in b.items()),F(0))-mu**2
    return s,n,e,moments
s,n,e,mom=binary(4)
stats=defaultdict(lambda:[0,0,0])
for x in range(1<<16):
    m=tuple(sum((x>>v)&1 for v in range(16) if s[v]==k) for k in range(2))
    K=sum(((x>>u)&1)*((x>>v)&1) for u,v in e)
    r=stats[m];r[0]+=1;r[1]+=K;r[2]+=K*K
for m,(N,S,S2) in stats.items():assert mom(m)==(F(S,N),F(S2,N)-F(S,N)**2)
print('BINARY L4 maps',1<<16,'strata',len(stats))
for L in (8,16):
    s,n,e,mom=binary(L)
    for j in (1,2,3):
        m=tuple(N*j//4 for N in n);a,v=mom(m)
        print('BINARY',L,j/4,'mean',float(a),'var',float(v),'sd',sqrt(v),'exact',a,v)

def falling(n,r):
    if r>n:return 0
    z=1
    for i in range(r):z*=n-i
    return z

def joint_patterns(L,mode):
    s,n,e=geom(L)
    # Each term is a set of required site/color pairs. Color 0 means material P,
    # 1 means fuel F, 2 means vacancy; in oriented mode 0..3 are oriented material.
    if mode=='ternary':
        t=[ [((u,0),(v,0)) for u,v in e],
            [((u,0),(v,1)) for u,v in e]+[((v,0),(u,1)) for u,v in e] ]
    else:
        # direction order east,south,west,north; each adjacency contributes 16 disjoint material assignments
        t=[ [((u,a),(v,b)) for u,v in e for a in range(4) for b in range(4)],
            [((u,d),(v,(d+2)%4)) for u,v in e for d in [0 if v-u==1 else 1]] ]
    C=3 if mode=='ternary' else 5
    def pat(*terms):
        a={}
        for term in terms:
            for v,c in term:
                if v in a and a[v]!=c:return None
                a[v]=c
        r=[0]*(len(n)*C)
        for v,c in a.items():r[s[v]*C+c]+=1
        return tuple(r)
    one=[Counter(pat(z) for z in terms) for terms in t]
    two={}
    for i,j in ((0,0),(0,1),(1,1)):
        # all ordered pairs; for square includes same term, correctly p(U)
        co=Counter()
        for z in t[i]:
            for w in t[j]:
                key=pat(z,w)
                if key is not None:co[key]+=1
        two[i,j]=co
    def moments(m):
        from functools import lru_cache
        @lru_cache(None)
        def p(r):
            num=den=1
            for k,N in enumerate(n):
                rs=r[k*C:(k+1)*C];den*=falling(N,sum(rs))
                for c in range(C):num*=falling(m[k][c],rs[c])
            return F(num,den)
        mu=tuple(sum((v*p(r) for r,v in z.items()),F(0)) for z in one)
        cov=tuple(sum((v*p(r) for r,v in two[i,j].items()),F(0))-mu[i]*mu[j] for i,j in ((0,0),(0,1),(1,1)))
        return mu,cov
    return s,n,e,t,C,moments

def check(L,mode):
    s,n,e,t,C,mom=joint_patterns(L,mode)
    stats=defaultdict(lambda:[0]*6)
    for x in product(range(C),repeat=L*L):
        m=tuple(tuple(sum(x[v]==c for v in range(len(x)) if s[v]==k) for c in range(C)) for k in range(len(n)))
        a,b=(sum(all(x[v]==c for v,c in z) for z in terms) for terms in t)
        st=stats[m];st[0]+=1;st[1]+=a;st[2]+=b;st[3]+=a*a;st[4]+=a*b;st[5]+=b*b
    for m,(N,A,B,AA,AB,BB) in stats.items():
        u,v=F(A,N),F(B,N)
        assert mom(m)==((u,v),(F(AA,N)-u*u,F(AB,N)-u*v,F(BB,N)-v*v)),(m,mom(m))
    print('JOINT exhaustive',mode,L,'maps',C**(L*L),'strata',len(stats))
check(3,'ternary');check(2,'oriented')
for L in (8,16):
    s,n,e,t,C,mom=joint_patterns(L,'ternary')
    for j in (1,2,3):
        m=tuple((N*j//4,N//4,N-(N*j//4+N//4)) for N in n)
        (a,b),(v,c,w)=mom(m)
        print('TERNARY',L,j/4,'fuel=.25','means',float(a),float(b),'vars',float(v),float(w),'cov',float(c),'corr',float(c)/sqrt(v*w) if v*w else None)
for L in (8,16):
    s,n,e=geom(L);C=5
    t=[((u,d),(v,(d+2)%4)) for u,v in e for d in [0 if v-u==1 else 1]]
    def pat(*terms):
        a={}
        for term in terms:
            for v,c in term:
                if v in a and a[v]!=c:return None
                a[v]=c
        r=[0]*(len(n)*C)
        for v,c in a.items():r[s[v]*C+c]+=1
        return tuple(r)
    one=Counter(pat(z) for z in t);two=Counter()
    for z,w in combinations(t,2):
        k=pat(z,w)
        if k is not None:two[k]+=1
    for frac in (F(1,2),F(1)):
        m=[]
        for N in n:
            M=int(N*frac);q,r=divmod(M,4);m.append(tuple(q+(i<r) for i in range(4))+(N-M,))
        def p(r):
            num=den=1
            for k,N in enumerate(n):
                rs=r[k*C:(k+1)*C];den*=falling(N,sum(rs))
                for c in range(C):num*=falling(m[k][c],rs[c])
            return F(num,den)
        mu=sum((v*p(r) for r,v in one.items()),F(0));var=mu+2*sum((v*p(r) for r,v in two.items()),F(0))-mu**2
        print('ORIENTED',L,str(frac),'counts',m,'mean',float(mu),'var',float(var),'sd',sqrt(var),'matching_bound',sum(sum(x[:4]) for x in m)//2)
