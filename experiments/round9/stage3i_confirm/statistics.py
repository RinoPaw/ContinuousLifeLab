"""Seed-level paired uncertainty, descriptive secondary comparisons."""
import csv,math
import numpy as np
from pathlib import Path
root=Path(__file__).resolve().parent
rows=list(csv.DictReader((root/"runs.csv").open()))
rng=np.random.default_rng(51201)
lines=["# Paired confirmation statistics","","Differences are first minus second. Percentile 95% paired seed bootstrap (10000 resamples); exact two-sided sign test with ties excluded. Survival uses exact McNemar on discordant pairs. No multiplicity adjustment; uncertainty descriptive.","","| Load | First vs second | Outcome | Mean difference | 95% CI | Positive/negative/tie | Exact p |","|---:|---|---|---:|---|---|---:|"]
def binom(a,b):
 n=a+b
 return min(1.,2*sum(math.comb(n,k) for k in range(min(a,b)+1))/2**n)
for pressure in (0.,.004):
 for a,b in (("bank_interrupt","reset_interrupt"),("bank","reset"),("bank_interrupt","bank"),("reset_interrupt","reset")):
  first=sorted((r for r in rows if float(r["pressure"])==pressure and r["arm"]==a),key=lambda r:int(r["seed"]))
  second=sorted((r for r in rows if float(r["pressure"])==pressure and r["arm"]==b),key=lambda r:int(r["seed"]))
  assert [int(r["seed"]) for r in first]==[int(r["seed"]) for r in second]==list(range(4600,4620))
  for k in ("survived","burden","wrong"):
   d=np.array([float(x[k])-float(y[k]) for x,y in zip(first,second)])
   resampled=d[rng.integers(0,len(d),size=(10000,len(d)))].mean(1)
   lo,hi=np.quantile(resampled,[.025,.975])
   pos=int((d>0).sum());neg=int((d<0).sum());ties=len(d)-pos-neg
   lines.append(f"| {pressure} | {a} vs {b} | {k} | {d.mean():.8f} | [{lo:.8f}, {hi:.8f}] | {pos}/{neg}/{ties} | {binom(pos,neg):.6f} |")
(root/"STATISTICS.md").write_text("\n".join(lines)+"\n")
print("\n".join(lines))
