"""Independently reconstruct causal choices from archived completed-group feedback."""
import csv,sys,gzip
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from continuous_life.foraging import *
root=Path(__file__).resolve().parent
plain=root/'choices.csv'
with (plain.open() if plain.exists() else gzip.open(root/'choices.csv.gz','rt')) as f:
 rows=list(csv.DictReader(f))
checked=0
for c in CONDITIONS:
 for seed in range(4900,4906):
  for arm in ARMS:
   h=[x for x in rows if x['condition']==c and int(x['seed'])==seed and x['arm']==arm]
   rng=ref.base.rng(seed,49031);initial=list(rng.permutation(3))
   count=np.zeros(3);total=np.zeros(3)
   for row in h:
    if arm.startswith('fixed'):
     idx=int(np.where(DW==int(arm[5:]))[0][0])
    elif arm=='random':idx=int(rng.integers(3))
    elif initial:idx=int(initial.pop(0))
    else:idx=int(np.argmax(total/np.maximum(count,.05)+.0005/np.sqrt(np.maximum(count,.05))))
    assert int(row['dwell'])==DW[idx],(c,seed,arm,row)
    if int(float(row['samples'])):
     if arm=='discounted':count*=.7;total*=.7
     count[idx]+=1;total[idx]+=float(row['reward'])
    checked+=1
print('PASS',checked,'decision records; only prior completed group rewards used')
