"""Compare blocked event timing and recorded receiver stocks, not full audit."""
import sys,json
from pathlib import Path
import numpy as np
root=Path(sys.argv[1]);out=[]
for d in (0,1):
    x,y=[np.fromfile(root/'branches'/f'd{d}_arm{a}'/'local_eligible.bin',dtype='<u8').reshape(-1,19).astype(np.int64) for a in (1,2)]
    x=x[x[:,12]==1];y=y[y[:,12]==1]
    lags=[]
    for k in sorted(set(x[:,11])|set(y[:,11])):
        a=x[x[:,11]==k];b=y[y[:,11]==k]
        n=min(len(a),len(b))
        lags.extend((np.abs(a[:n,0]-b[:n,0])/4096).tolist())
    out.append(dict(direction=d,n=[len(x),len(y)],matched=len(lags),mean_abs_lag=float(np.mean(lags)) if lags else None,max_abs_lag=float(max(lags)) if lags else None,mean_recorded_stocks=[a[:,13:16].mean(0).tolist() for a in (x,y)]))
print(json.dumps(out))
