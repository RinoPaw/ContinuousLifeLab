import csv
from pathlib import Path
r=list(csv.DictReader(Path('runs/stage3h-controls/runs.csv').open()))
assert len(r)==18
g={a:[x for x in r if x['arm']==a] for a in ('fixedA','fixedB','mapping')}
def avg(a,k):
 z=[float(x[f'phase{k}_net']) for x in g[a] if x[f'phase{k}_net']!='']
 return sum(z)/len(z) if z else float('-inf')
assert all(int(x['survived']) and all(float(x[f'phase{k}_net'])>0 for k in range(4)) for x in g['mapping'])
for k in range(4):
 a,b=('fixedA','fixedB') if k%2==0 else ('fixedB','fixedA')
 print(k,avg(a,k),avg(b,k),flush=True)
 assert avg(a,k)>max(0,avg(b,k))
print('PASS discriminative feasibility gate')
