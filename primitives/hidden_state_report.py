import json,csv
from pathlib import Path
import numpy as np
rows=[]
for split in ('pilot','validation'):
    for p in sorted(Path('hidden_'+split).glob('*.json')):
        r=json.loads(p.read_text());r['split']=split;rows.append(r)
assert len(rows)==48
agg=[]
for split in ('pilot','validation'):
    for masked in (False,True):
        for mode in ('lift','local','temporal'):
            rr=[r for r in rows if (r['split'],r['masked'],r['mode'])==(split,masked,mode)]
            q=dict(split=split,masked=masked,mode=mode,n=len(rr))
            for t in ('0','100','250','500'):
                for k in rr[0]['checkpoints'][t]:q[f't{t}_{k}']=float(np.mean([r['checkpoints'][t][k] for r in rr]))
            agg.append(q)
            if split=='validation':
                print(mode,masked,'move',*[round(q[f't500_move_mse_g{g}'],5) for g in (0,4,12)],'direction',*[round(q[f't500_direction_g{g}'],5) for g in (0,4,12)],'bilinear',*[round(q[f't500_bilinear_decode_g{g}'],5) for g in (0,4,12)],'linear',round(q['t500_linear_decode_g4'],5),'roll',*[round(q[f't500_roll{i}'],5) for i in (1,2,4,8)],'H2/H1/shift',*[round(q[f't500_{k}_success'],5) for k in ('H2','H1','shift')],'regret',*[round(q[f't500_{k}_regret'],5) for k in ('H2','H1','shift','random','oracle_H1')])
                print('individual direction g4', [round(r['checkpoints']['500']['direction_g4'],4) for r in rr]); print('individual move g4', [round(r['checkpoints']['500']['move_mse_g4'],5) for r in rr]); print('learn g4', [round(q[f't{t}_move_mse_g4'],4) for t in ('0','100','250','500')]); print('pair separation g4',q['t500_pair_sep_g4'])
Path('summary.json').write_text(json.dumps(agg,indent=2))
with open('summary.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(agg[0]));w.writeheader();w.writerows(agg)
print('RUNS',len(rows),'transitions',sum(r['steps'] for r in rows),'observed',sum(r['observed'] for r in rows),'params',rows[0]['params'])
