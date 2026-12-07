import csv
for tag in ('zero','stress'):
 rows=list(csv.DictReader(open('runs/stage3i-'+tag+'-reference/runs.csv')))
 assert len(rows)==6
 assert all(int(r['survived']) for r in rows)
 for i in range(6):
  mean=sum(float(r[f'phase{i}_net']) for r in rows)/6
  print(tag,i,mean,flush=True)
  assert mean>0
print("PASS feasibility")
