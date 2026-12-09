"""Algebraic COT/RAF and certified-edge closure fixtures, not life tests."""
from collections import namedtuple
import numpy as np
from scipy.optimize import linprog
R=namedtuple('R','reactants products catalysts')
def reachable(food,rs):
    s=set(food)
    while True:
        t=s|{p for r in rs if set(r.reactants)<=s for p in r.products}
        if t==s:return s
        s=t
def cot(S,rs):
    S=set(S); enabled=[r for r in rs if set(r.reactants)<=S]
    if any(not set(r.products)<=S for r in enabled):return False
    if not enabled:return True # vacuous; no activity implied
    N=np.array([[r.products.count(x)-r.reactants.count(x) for r in enabled] for x in sorted(S)])
    return bool(linprog(np.zeros(len(enabled)),A_ub=-N,b_ub=np.zeros(len(S)),bounds=[(1,None)]*len(enabled),method='highs').success)
def maxraf(food,rs):
    rs=list(rs)
    while True:
        s=reachable(food,rs)
        t=[r for r in rs if set(r.reactants)<=s and set(r.catalysts)&s]
        if t==rs:return t
        rs=t
def closure(nodes,edges):
    nodes=set(nodes); edges={(a,b) for a,b in edges if a in nodes and b in nodes and a!=b}
    closed=bool(nodes) and all(any(a==x for a,b in edges) and any(b==x for a,b in edges) for x in nodes)
    def reach(x):
        s={x}
        while True:
            t=s|{b for a,b in edges if a in s}
            if s==t:return s
            s=t
    # Strong connectivity is a stronger graph fixture, not the definition of strict closure.
    return closed,closed and all(reach(x)==nodes for x in nodes)
def test():
    ab=R(('a',),('b',),());ba=R(('b',),('a',),())
    decay=[R((x,),(),()) for x in ('a','b')]
    core=[R(('f1','f2'),('a',),('d',)),R(('f2','f3'),('b','c'),('a',)),R(('a','b'),('d',),('c',))]
    food={'f1','f2','f3'}
    checks={
        'COT_balanced_cycle':cot('ab',[ab,ba]),
        'COT_decay_cycle_rejected':not cot('ab',[ab,ba]+decay),
        'COT_nonclosed_rejected':not cot('a',[ab]),
        'RAF_core':len(maxraf(food,core))==3,
        'RAF_missing_catalyst_rejected':not maxraf(food,core[:-1]),
        'RAF_unreachable_rejected':not maxraf(food,[R(('a',),('b',),('b',)),R(('b',),('a',),('a',))]),
        'closure_reciprocal':closure('ab',[('a','b'),('b','a')])==(True,True),
        'closure_one_way_rejected':closure('ab',[('a','b')])==(False,False),
        'closure_disjoint_cycles':closure('abcd',[('a','b'),('b','a'),('c','d'),('d','c')])==(True,False),
        'closure_material_only_rejected':closure('ab',[])==(False,False),
        'closure_self_loop_only_rejected':closure('a',[('a','a')])==(False,False),
    }
    for k,v in checks.items():print(k, 'PASS' if v else 'FAIL')
    assert all(checks.values())
if __name__=='__main__':test()
