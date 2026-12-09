import json,csv,sys
from pathlib import Path
import numpy as np
p=Path(sys.argv[1]);m=json.loads((p/"complete.json").read_text());n=0
for L,s,a in m["runs"]+m["masks"]:
 q=p/f"{L}_{s}_{a}"
 for r in csv.DictReader((q/"run.csv").open()):
  stem=f"history_{L}_16_{s}_2_4_{r['arm']}_{r['t']}"
  x=np.fromfile(q/(stem+".bin"),dtype="<i4").reshape(L*L,11)
  b=np.fromfile(q/(stem+".bound"),dtype="<i4").reshape(L*L,4)
  assert np.all(x[:,1:10]>=0) and np.all(b>=0) and np.all(b.sum(1)<=2)
  g=x[x[:,0]>=0,0]
  mass=x[:,2:6].sum(0)+x[:,6:10].sum(0)+b.sum(0)+np.bincount(g//4,minlength=4)+np.bincount(g%4,minlength=4)
  assert list(mass)==[int(r[f"mass{k}"]) for k in range(4)]
  assert int(x[:,1].sum()+x[:,6:10].sum()+b.sum())==int(r["energy"])
  assert int(r["energy"])+int(r["heat"])==int(r["e0"])+int(r["feed"])
  if a in ("B","BR"):assert not b[x[:,0]<0].any()
  n+=1
print("independent snapshot audits",n)
