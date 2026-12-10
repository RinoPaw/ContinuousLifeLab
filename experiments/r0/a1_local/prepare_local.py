"""Create development-only quota plans from discovery counts, never held-forward outcomes."""
import argparse,json
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser()
p.add_argument("summary",type=Path);p.add_argument("out",type=Path)
p.add_argument("--seed",type=int,required=True);p.add_argument("--arm",choices=["N","B"],required=True)
p.add_argument("--width",type=int,choices=[16,32],default=32)
p.add_argument("--block",type=int,choices=[64,128,256,512],default=128)
p.add_argument("--quota",type=int,choices=[8,16,24,32],default=16)
a=p.parse_args()
assert 261600<=a.seed<261640,"existing development seeds only; formal validation prohibited"
rows=json.loads(a.summary.read_text())
row=next(r for r in rows if r["seed"]==a.seed and r["arm"]==a.arm)
w=next(x for x in row["scales"] if x["width"]==a.width)
a.out.mkdir(parents=True,exist_ok=False)
k=a.block//64
for d,counts in enumerate(w["windows"][0]):
    A,B=counts["source"],counts["target"]
    assert 0<=A<1024 and 0<=B<1024 and A!=B
    t=np.array(counts["target_by_product"]).reshape(8//k,k,16).sum(axis=1).ravel()
    c=np.array(counts["control_by_product"]).reshape(8//k,k,16).sum(axis=1).ravel()
    cap=np.minimum(t,c);q=np.zeros_like(cap)
    for _ in range(min(a.quota,int(cap.sum()))):
        q[int(np.argmax(np.where(q<cap,cap/(q+1),-1)))]+=1
    for arm in (0,1,2):
        fields=[arm,w["tile"],a.width,A,B,a.block,*map(int,q)]
        (a.out/f"d{d}_arm{arm}.txt").write_text(" ".join(map(str,fields))+"\n")
    print(d,A,B,int(q.sum()))
