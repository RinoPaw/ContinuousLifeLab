"""Exact algebraic accessibility and functional aggregation audit; no native run."""
from collections import defaultdict,Counter
from itertools import permutations
import json
I=tuple(range(8))
def base(j):
    return tuple(i^1 if j==0 else i^(2 if i&1 else 0) if j==1 else i^(4 if i&3==3 else 0) if j==2 else (i&4)|((i&1)<<1)|((i&2)>>1) if j==3 else (i&1)|((i&2)<<1)|((i&4)>>1) for i in I)
def comp(a,b):return tuple(a[i] for i in b)
def ordered(a):return tuple(x&3 for x in a[:5])
def F(a):
    x,b,c,d,e=ordered(a)
    b,c=4*b+c,4*d+e
    return 256*x+16*min(b,c)+max(b,c)
G=[base(i) for i in range(5)]
q=[I];seen={I}
for a in q:
    for b in G:
        c=comp(a,b)
        if c not in seen:seen.add(c);q.append(c)
assert seen==set(permutations(I))
classes=defaultdict(list);ordgroups=defaultdict(list)
for a in q:classes[F(a)].append(a);ordgroups[ordered(a)].append(a)
witness=None;noncongruent=0
for k,ps in ordgroups.items():
    hit=False
    for a in ps:
        for b in G:
            x,y=F(comp(ps[0],b)),F(comp(a,b))
            if x!=y:
                if witness is None:witness=dict(ordered=k,p=ps[0],q=a,partner=b,p_child=x,q_child=y)
                hit=True;break
        if hit:break
    noncongruent+=hit
result=dict(generators=G,reachable=len(seen),immediate_classes=len(classes),class_sizes=dict(Counter(map(len,classes.values()))),ordered_classes=len(ordgroups),ordered_groups_noncongruent=noncongruent,witness=witness)
print(json.dumps(result,indent=2))
