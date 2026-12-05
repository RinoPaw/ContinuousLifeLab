"""Active probe controls for the actual terminal-entropy + action-cost objective."""
import argparse
import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import active_probe as ap

# H2 zero-cost isolates action-cost effect. Rule-only isolates polarity entropy.
# H3/H4 test horizon extension under the same actual objective.
CONTROLS = {
    'mpc2': (2, 1., .25, False),
    'commit2': (2, 1., .25, True),
    'mpc2_no_cost': (2, 0., .25, False),
    'mpc2_rule_only': (2, 1., 0., False),
    'mpc2_rule_only_no_cost': (2, 0., 0., False),
    'mpc3': (3, 1., .25, False),
    'mpc4': (4, 1., .25, False),
}
ORIGINAL_OP = ap.operators
ORIGINAL_DECIDE = ap.decide
COST = ap.COST.copy()


@lru_cache(maxsize=4)
def plan(h):
    return ORIGINAL_OP(h)


def decision(p, plan, tie, whole=False, cost_weight=1., polarity_weight=.25):
    seq, op, branches = plan
    # Bound memory for H4 without changing the objective.
    bests = []
    for start in range(0, len(p), 16):
        stop = start + 16
        x = (p[start:stop] @ op).reshape(-1, len(seq), branches, 4)
        mass = x.sum(-1)
        pc = x.reshape(-1, len(seq), branches, 2, 2).sum(-2)
        pm = x.reshape(-1, len(seq), branches, 2, 2).sum(-1)
        ec = (ap.ent(pc) - ap.ent(mass[..., None])).sum(-1)
        em = (ap.ent(pm) - ap.ent(mass[..., None])).sum(-1)
        score = ec + polarity_weight * em + .3 * cost_weight * COST[seq].sum(1)
        bests.append(seq[np.argmin(score + 1e-10 * tie[start:stop, seq[:, 0]], axis=1)])
    best = np.concatenate(bests, axis=0)
    return best if whole else best[:, 0]


def run(seed, mode, n, steps):
    h, cost, polarity, commit = CONTROLS[mode]
    ap.operators = lambda unused: plan(h)
    ap.decide = lambda p, pl, tie, whole=False: decision(
        p, pl, tie, whole, cost, polarity)
    try:
        q = ap.run(seed, 'commit2' if commit else 'mpc2', n, steps)
    finally:
        ap.operators = ORIGINAL_OP
        ap.decide = ORIGINAL_DECIDE
    q.update(mode=mode, horizon=h, cost_weight=cost,
             polarity_weight=polarity, committed=commit)
    return q


def selftest():
    ap.selftest()
    r = np.random.default_rng(82)
    p = r.dirichlet(np.ones(16), size=19)
    tie = r.random((19, 3))
    assert np.array_equal(ORIGINAL_DECIDE(p, plan(2), tie, True),
                          decision(p, plan(2), tie, True))
    print('PASS original-objective decision parity')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--selftest', action='store_true')
    p.add_argument('--modes', default='mpc2,commit2,mpc2_no_cost,mpc2_rule_only,mpc2_rule_only_no_cost')
    p.add_argument('--seeds', default='3,4,5,6,7')
    p.add_argument('--n', type=int, default=128)
    p.add_argument('--steps', type=int, default=256)
    p.add_argument('--out', default='active_controls_report')
    a = p.parse_args()
    selftest()
    if a.selftest:
        return
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for mode in a.modes.split(','):
        for seed in map(int, a.seeds.split(',')):
            path = out / f'{mode}_{seed}_n{a.n}_t{a.steps}.json'
            if path.exists():
                q = json.loads(path.read_text())
            else:
                q = run(seed, mode, a.n, a.steps)
                tmp = path.with_suffix('.tmp')
                tmp.write_text(json.dumps(q, indent=2))
                tmp.replace(path)
            rows.append(q)
            print(json.dumps(q), flush=True)
    metrics = ('context_acc', 'polarity_acc', 'confidence90', 'brier',
               'mse', 'entropy', 'probe_pair_rate', 'cost', 'hold', 'flip', 'move')
    summary = [dict(mode=m, seeds=sum(q['mode'] == m for q in rows),
                    **{k: float(np.mean([q[k] for q in rows if q['mode'] == m]))
                       for k in metrics}) for m in a.modes.split(',')]
    (out / 'summary.json').write_text(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
