"""Exact finite-horizon preparation fixture; no native chemistry or formal seed use."""
import math,json
from pathlib import Path
C=.05
WRONG=.1
RIGHT=.9
T=10

def exact(lam,accuracy,policy):
    # hidden future challenge type b is uniform; cue v matches b with probability accuracy.
    # policy is a fixed lookup, not a learner. Preparation costs a 5% immediate survival hazard.
    total=0.
    for b in (0,1):
        for v in (0,1):
            pc=.5*(accuracy if v==b else 1-accuracy)
            if policy=='none': actions=[(None,1.)]
            elif policy=='random': actions=[(0,.5),(1,.5)]
            elif policy=='cue': actions=[(v,1.)]
            elif policy=='inverted': actions=[(1-v,1.)]
            else: raise ValueError(policy)
            for a,pa in actions:
                total+=pc*pa*(1 if a is None else 1-C)*((1-lam)+lam*(RIGHT if a==b else WRONG))
    return total

def formula(lam,accuracy,policy):
    base=1-lam*(1-WRONG)
    if policy=='none': return base
    a={'random':.5,'cue':accuracy,'inverted':1-accuracy}[policy]
    return (1-C)*(base+lam*(RIGHT-WRONG)*a)

def mi(a):
    return 1+a*math.log2(a)+(1-a)*math.log2(1-a)

if __name__=='__main__':
    rows=[]
    for lam in (.02,.1,.2):
        for accuracy,policy in ((.8,'none'),(.8,'random'),(.8,'cue'),(.8,'inverted'),(.5,'cue')):
            s=exact(lam,accuracy,policy)
            assert math.isclose(s,formula(lam,accuracy,policy),abs_tol=1e-12)
            rows.append(dict(hazard=lam,cue_accuracy=accuracy,policy=policy,cue_entropy_bits=1.,cue_information_bits=mi(accuracy),action_match_probability=None if policy=='none' else {'random':.5,'cue':accuracy,'inverted':1-accuracy}[policy],survival_one_round=s,survival_ten_rounds=s**T))
    thresholds={str(a):C/(C*(1-WRONG)+(1-C)*(RIGHT-WRONG)*a) for a in (.2,.5,.8)}
    result=dict(parameters=dict(cost=C,wrong=WRONG,right=RIGHT,rounds=T),rows=rows,thresholds=thresholds)
    Path(__file__).with_name('results.json').write_text(json.dumps(result,indent=2)+'\n')
    for row in rows:print(row['hazard'],row['cue_accuracy'],row['policy'],round(row['survival_one_round'],6),round(row['survival_ten_rounds'],6))
    print('thresholds',thresholds)
