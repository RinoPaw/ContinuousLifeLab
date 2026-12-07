"""Frozen F01/F02 exploratory reference; Python 3 + NumPy."""
import argparse
import hashlib
import json
import platform
from pathlib import Path

import numpy as np


def digest(x):
    return hashlib.sha256(np.asarray(x, dtype='<f8').tobytes()).hexdigest()


def f01(dt):
    results = []
    for law in ('linear', 'bistable'):
        def evolve(x, u, duration):
            for _ in range(round(duration / dt)):
                x += dt * ((-x if law == 'linear' else x - x**3) + u)
            return x
        a, b = [evolve(0., u, 4.) for u in (-.8, .8)]
        end_a, end_b = [evolve(x, 0., 40.) for x in (a, b)]
        probe_a, probe_b = [evolve(x, .1, 1.) for x in (end_a, end_b)]
        reset_a, reset_b = [evolve(0., .1, 1.) for _ in range(2)]
        results.append(dict(law=law, dt=dt, pulse_gap=abs(a-b),
                            retained_gap=abs(end_a-end_b),
                            probe_gap=abs(probe_a-probe_b),
                            reset_gap=abs(reset_a-reset_b)))
    return results


def laplacian(x):
    return sum(np.roll(x, s, axis=a) for a in (0, 1) for s in (-1, 1)) - 4*x


def metrics(x, rate=None):
    mean = float(x.mean())
    z = x - mean
    var = float(np.mean(z*z))
    cov = sum(float(np.mean(z*np.roll(z, 1, axis=a))) for a in (0, 1))/2
    walls = sum(float(np.mean((x > 0) != (np.roll(x, 1, axis=a) > 0))) for a in (0, 1))/2
    return dict(mean=mean, variance=var, correlation=cov/var if var >= 1e-12 else None,
                boundary_fraction=walls, activity=None if rate is None else float(np.mean(np.abs(rate))),
                hash=digest(x))


def f02(seed, dt, arm):
    x = np.random.default_rng(seed).normal(0, .1, (48, 48))
    out = dict(seed=seed, dt=dt, arm=arm, snapshots={'0':metrics(x)})
    for step in range(1, round(40/dt)+1):
        rate = np.zeros_like(x)
        if arm != 'diffusion':
            rate += x - x**3
        if arm != 'independent':
            rate += .2*laplacian(x)
        x = x + dt*rate
        if step in (round(10/dt), round(40/dt)):
            out['snapshots'][str(round(step*dt))] = metrics(x, rate)
        if not np.isfinite(x).all():
            raise ArithmeticError('non-finite state')
    return out


def summary(rows):
    ret = []
    keys = ('variance','correlation','boundary_fraction','activity')
    for dt in (.1,.05):
        for arm in ('independent','coupled','diffusion'):
            selected = [r['snapshots']['40'] for r in rows if r['dt']==dt and r['arm']==arm]
            data = {}
            for k in keys:
                v = [r[k] for r in selected if r[k] is not None]
                data[k] = dict(mean=float(np.mean(v)), min=float(np.min(v)), max=float(np.max(v))) if v else None
            ret.append(dict(dt=dt,arm=arm,n=len(selected),**data))
    return ret


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--output', required=True)
    args = p.parse_args()
    path = Path(args.output)
    if path.exists():
        raise FileExistsError(path)
    one = [r for dt in (.05,.025) for r in f01(dt)]
    two = [f02(seed,dt,arm) for seed in range(100,112) for dt in (.1,.05)
           for arm in ('independent','coupled','diffusion')]
    assert len(two)==72
    assert all(r['reset_gap']==0 for r in one)
    assert all(r['retained_gap']<1e-12 for r in one if r['law']=='linear')
    assert all(r['retained_gap']>1.99 for r in one if r['law']=='bistable')
    assert all(len({r['snapshots']['0']['hash'] for r in two if r['seed']==seed})==1 for seed in range(100,112))
    result=dict(python=platform.python_version(),numpy=np.__version__,f01=one,f02=two,summary=summary(two))
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x') as f:
        json.dump(result,f,indent=2,allow_nan=False)
    print(json.dumps(dict(f01=one,summary=result['summary']),indent=2,allow_nan=False))

if __name__=='__main__':
    main()
