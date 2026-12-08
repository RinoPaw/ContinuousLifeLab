"""Passive reaction-network observer. It never updates the world."""
from dataclasses import dataclass
from collections import Counter
import numpy as np
@dataclass(frozen=True)
class Reaction:
    reactants: tuple
    products: tuple
    catalysts: tuple=()
def closure(reactions,food,ids):
    reachable=set(food)
    while True:
        new=reachable.copy()
        for idx in ids:
            r=reactions[idx]
            if set(r.reactants)<=reachable:new.update(r.products)
        if new==reachable:return new
        reachable=new
def raf(reactions,food,ids=None):
    ids=set(range(len(reactions)) if ids is None else ids)
    while ids:
        reachable=closure(reactions,food,ids)
        keep={i for i in ids if set(reactions[i].reactants)<=reachable and set(reactions[i].catalysts)&reachable}
        if keep==ids:return sorted(ids)
        ids=keep
    return []
def scc(nodes,edges):
    # Small graph reachability, deterministic; directed cycles are NOT sufficient for RAF.
    adj={n:set() for n in nodes}
    for a,b in edges:adj[a].add(b)
    def reach(a):
        seen={a};todo=[a]
        while todo:
            for b in adj[todo.pop()]-seen:seen.add(b);todo.append(b)
        return seen
    remaining=set(nodes);result=[]
    while remaining:
        a=min(remaining);group={b for b in reach(a) if a in reach(b)}
        result.append(sorted(group));remaining-=group
    return sorted(result,key=lambda x:(-len(x),x))
def observe(reactions,food,flux,catalytic_flux,relative=.01,absolute=1e-9):
    flux=np.asarray(flux);cat=np.asarray(catalytic_flux)
    assert len(flux)==len(cat)==len(reactions) and np.all(cat>=-1e-12) and np.all(cat<=flux+1e-12)
    active=[i for i,f in enumerate(flux) if f>=absolute and f>=relative*flux.sum()]
    catalytic=[i for i in active if cat[i]>=absolute and cat[i]>=relative*cat.sum()]
    groups=scc(catalytic,[(a,b) for a in catalytic for b in catalytic if set(reactions[a].products)&set(reactions[b].catalysts)])
    cycles=[g for g in groups if len(g)>1 or set(reactions[g[0]].products)&set(reactions[g[0]].catalysts)]
    balance=Counter()
    for i,r in enumerate(reactions):
        for a in r.reactants:balance[a]-=float(flux[i])
        for b in r.products:balance[b]+=float(flux[i])
    return dict(active=active,catalytic=catalytic,raf=raf(reactions,food,catalytic),cycles=cycles,
                flux_share=float(cat.sum()/max(flux.sum(),1e-30)),balance=dict(balance))
def selftest():
    r=[Reaction(('F',),('A',),('B',)),Reaction(('F',),('B',),('A',)),Reaction(('X',),('Y',),('Y',))]
    assert raf(r,{'F'})==[0,1]
    assert raf(r,{'F'},[0])==[]
    q=observe(r,{'F'},[1,1,0],[1,1,0])
    assert q['cycles']==[[0,1]] and q['raf']==[0,1] and q['balance']=={'F':-2,'A':1,'B':1,'X':0,'Y':0}
    assert not observe(r,{'F'},[1,1,0],[0,0,0])['raf']
    print('observer self-tests passed')
if __name__=='__main__':selftest()
