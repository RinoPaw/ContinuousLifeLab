"""Post-hoc recurrence transition window, not a promotion criterion."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from continuous_life.context_forage import *
for k in (2,3):
 print("recurrence",k,"first 1000 ticks")
 for arm in ("mapping","pooled","reset","bank"):
  vals=[]
  for s in range(5002,5008):
   folder=Path("runs/stage3h-"+("controls" if arm=="mapping" else "learned"))
   with np.load(folder/f"{s}_{arm}.npz",allow_pickle=False) as z:
    d=dict(zip(COLS,z["trace"].T));a=k*3000;sl=slice(a,a+1000)
    vals.append([np.mean(d["delivered"][sl]-env.BASAL-d["motor"][sl]),np.mean(d["intake"][sl]-env.BASAL-d["motor"][sl]),np.mean(d["choice"][sl]!=k%2),min(d["next_E"][sl])])
  print(arm,"mean delivered net, acquisition net, wrong-option exposure, minimum reserve",np.mean(vals,axis=0))
