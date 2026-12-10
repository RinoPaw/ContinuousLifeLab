"""Audit policy log consistency and actual lineage events. Not a full prestate replay."""
import argparse,json
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument("run",type=Path);p.add_argument("plan",type=Path);a=p.parse_args()
arm,tile,w,A,B,k,*quota=map(int,a.plan.read_text().split())
assert arm in (0,1,2) and len(quota)==512//k*16
def ev(r,i):return (int(r)>>(3*i))&7
def cls(r):
    b=4*(ev(r,1)&3)+(ev(r,2)&3);c=4*(ev(r,3)&3)+(ev(r,4)&3)
    return (ev(r,0)&3)*256+16*min(b,c)+max(b,c)
def comp(r,s):return sum(ev(r,ev(s,i))<<(3*i) for i in range(8))
def reg(i):return (i//64//w)*(64//w)+(i%64//w)
def nb(i,d):return ((i//64+(d==0)-(d==1))%64)*64+(i%64+(d==2)-(d==3))%64
def records(name,n):
    f=a.run/name;assert f.stat().st_size%(n*8)==0
    return np.fromfile(f,dtype="<u8").reshape(-1,n)
log=records("local_eligible.bin",19)
h=records("lineage.bin",8); births=h[h[:,1]==1]
birth_at={int(x[0]):x for x in births if 1024*4096<=x[0]<1536*4096}
assert len(birth_at)==sum((births[:,0]>=1024*4096)&(births[:,0]<1536*4096))
allrows=h[h[:,1]!=2];ids={int(x[2]):x for x in allrows}
used=[0]*len(quota);seen=set();last=-1;categories=[0,0,0];passed=0
for row in log:
    t,i,j,opp,actor,partner_id,g,r,z,nr,cat,s,blocked,v,f,e,before,choice,partner=map(int,row)
    assert t>last;last=t
    assert 1024*4096<=t<1536*4096 and reg(i)==reg(j)==tile
    assert any(j==nb(i,d) and opp==nb(i,d^1) for d in range(4))
    assert v>0 and f>0 and 0<=e<=4 and choice in (0,1)
    assert z==4*(ev(r,1 if choice else 3)&3)+(ev(r,2 if choice else 4)&3)
    assert actor in ids and int(ids[actor][3])==i and int(ids[actor][6])==g and int(ids[actor][7])==r
    assert (partner_id==0)==(partner==0xffffffff)
    if partner_id:assert int(ids[partner_id][3])==opp and int(ids[partner_id][7])==partner
    expected=r if partner==0xffffffff else (comp(r,partner) if choice else comp(partner,r))
    assert nr==expected
    x,y=cls(r),cls(nr);expected_cat=1 if (x,y)==(A,B) else 2 if x not in (A,B) and y not in (A,B) else 0
    assert cat==expected_cat!=0 and s==((t//4096-1024)//k)*16+z and before==used[s]
    assert blocked==int(arm==cat and before<quota[s]);used[s]+=blocked;categories[cat]+=1
    if blocked:assert t not in birth_at
    else:
        b=birth_at[t];assert tuple(map(int,b[3:8]))==(j,actor,partner_id,z,nr)
        seen.add(t);passed+=1
# Cross-check every actually executed qualifying birth, not all failed opportunities.
for t,b in birth_at.items():
    j,actor,partner,z,nr=map(int,b[3:8]);src=ids[actor];i=int(src[3])
    x,y=cls(src[7]),cls(nr)
    if reg(i)==reg(j)==tile and ((x,y)==(A,B) or (x not in (A,B) and y not in (A,B))):assert t in seen
print(json.dumps(dict(log_rows=len(log),category_counts=categories,blocked=sum(used),planned=sum(quota),executed_eligible=passed,used=used,limits="logged prestate assertions only; omitted blocked opportunities require independent native replay")))
