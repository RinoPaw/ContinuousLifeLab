import sys,csv,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from continuous_life.schedule import *
root=Path(__file__).resolve().parent
s=np.stack([screen(k,300) for k in (4700,4701)])
k=int(np.argmax(s.min(0)))
with (root/'screen.csv').open('w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['dwell','travel','form','seed4700','seed4701','worst'])
 for c,v in zip(CANDIDATES,s.T):w.writerow([*c,*v,min(v)])
result=dict(candidate=CANDIDATES[k],worst=float(s[:,k].min()),source_sha256=hashlib.sha256(Path('continuous_life/schedule.py').read_bytes()).hexdigest(),positive=int((s.min(0)>0).sum()))
(root/'selection.json').write_text(json.dumps(result,indent=2)+'\n')
print(result)
