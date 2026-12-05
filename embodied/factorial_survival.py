"""Paired survival ablation; original pilot is left unchanged."""
import argparse
import json
import math
from collections import Counter
from pathlib import Path

import numpy as np
from survival_agent import Agent
from survival_env import World, N, selftest as envtest

LEVELS = (100, 75, 50, 25, 10, 0)
CELLS = ((False, 1), (True, 1), (False, 4), (True, 4))


class FactorAgent(Agent):
    def __init__(self, seed, memory, horizon, progress=False):
        if horizon not in (1, 4):
            raise ValueError(horizon)
        super().__init__(seed, 'reactive' if horizon == 1 else
                         'progress' if progress else 'planner')
        self.memory = memory

    def observe(self, o, reset=False):
        # The original Agent couples map clearing to its horizon label.
        # Keep its action/learning implementation and decouple observation.
        if reset:
            self.pos = (0, 0)
        if not self.memory:
            self.map.fill(-1)
        i, j = self.pos
        self.map[np.ix_((i + np.arange(-2, 3)) % N,
                        (j + np.arange(-2, 3)) % N)] = o[0]
        self.visits[self.pos] += 1
        self.known.update(map(tuple, np.argwhere(self.map != -1)))


class ScarcityWorld(World):
    """Thin the initial food stock; consumed food still relocates as before.

    Independent thinning RNG leaves the original world stream untouched.
    The retained food positions are nested across pressure levels.
    """
    def __init__(self, seed, percent):
        super().__init__(seed)
        if percent not in LEVELS:
            raise ValueError(percent)
        positions = np.argwhere(self.grid == self.ids['food'])
        order = np.random.default_rng(seed + 200000).permutation(len(positions))
        keep = int(math.floor(len(positions) * percent / 100 + 0.5))
        for i in order[keep:]:
            self.grid[tuple(positions[i])] = 0
        self.initial_food = keep


def run(seed, memory, horizon, percent, steps, progress=False):
    w = ScarcityWorld(seed, percent)
    b = FactorAgent(seed, memory, horizon, progress)
    o = w.observation()
    b.observe(o, True)
    events = Counter()
    action_counts = Counter()
    energy = []
    deaths = life = longest = low = 0
    first_process = first_cooked = None
    pending = []
    recovery_eligible = recovery_success = 0
    for t in range(1, steps + 1):
        a = b.action(o)
        new, reward, dead, event = w.step(a)
        novel = b.learn(a, o, new, reward)
        events[event] += 1
        action_counts[a] += 1
        energy.append(new[1])
        low += new[1] < 25
        life += 1
        longest = max(longest, life)
        if event == 'process' and first_process is None:
            first_process = t
        if event == 'cooked' and first_cooked is None:
            first_cooked = t
        # A novel interaction key within 20 subsequent ticks after misuse.
        # Death before recovery is failure; end-of-run incomplete windows
        # are censored unless success/failure was already observed.
        outstanding = []
        for start in pending:
            if dead or (a >= 4 and novel) or t - start >= 20:
                recovery_eligible += 1
                recovery_success += int(not dead and a >= 4 and novel)
            else:
                outstanding.append(start)
        pending = outstanding
        if event == 'misuse':
            if dead:
                recovery_eligible += 1
            else:
                pending.append(t)
        if dead:
            deaths += 1
            life = 0
            new = w.reset_body()
            b.observe(new, True)
        o = new
    freqs = np.array(list(action_counts.values()), float) / steps
    return dict(seed=seed, memory=memory, horizon=horizon, percent=percent,
                progress=progress, steps=steps, initial_food=w.initial_food,
                deaths=deaths, mean_energy=float(np.mean(energy)),
                longest_life=longest, low_steps=int(low),
                process=events['process'], cooked=events['cooked'],
                food=events['food'], misuse=events['misuse'],
                craft_per_1000=1000 * events['process'] / steps,
                first_process=first_process, first_cooked=first_cooked,
                recovery_eligible=recovery_eligible,
                recovery_success=recovery_success,
                recovery_censored=len(pending),
                action_entropy=float(-np.sum(freqs * np.log(freqs))),
                learned_effects=len(b.model), map_coverage=len(b.known))


def summarize(rows, seeds, levels):
    metrics = ('mean_energy', 'deaths', 'process', 'cooked', 'low_steps',
               'craft_per_1000', 'action_entropy')
    result = []
    for level in levels:
        by = {(r['seed'], r['memory'], r['horizon']): r for r in rows
              if r['percent'] == level and not r['progress']}
        effects = {}
        for metric in metrics:
            per_seed = []
            for s in seeds:
                a, b, c, d = [by[s, m, h][metric] for m, h in CELLS]
                per_seed.append((b-a, c-a, d-b-c+a,
                                 ((b-a)+(d-c))/2, ((c-a)+(d-b))/2))
            x = np.array(per_seed)
            labels = ('memory_at_h1', 'horizon_without_memory', 'interaction',
                      'memory_main', 'horizon_main')
            effects[metric] = {k: dict(mean=float(x[:, i].mean()),
                                      paired_values=x[:, i].tolist())
                               for i, k in enumerate(labels)}
        groups = []
        for m, h in CELLS:
            rr = [by[s, m, h] for s in seeds]
            eligible = sum(r['recovery_eligible'] for r in rr)
            groups.append(dict(memory=m, horizon=h, seeds=len(rr),
                               **{k: float(np.mean([r[k] for r in rr]))
                                  for k in metrics},
                               first_process_ticks=[r['first_process'] for r in rr],
                               first_cooked_ticks=[r['first_cooked'] for r in rr],
                               recovery_eligible=eligible,
                               recovery_rate=(sum(r['recovery_success'] for r in rr)
                                              / eligible if eligible else None)))
        result.append(dict(percent=level, groups=groups, effects=effects))
    return result


def selftest():
    envtest()
    for m, h in CELLS:
        b = FactorAgent(3, m, h)
        b.map[6, 6] = 99
        b.observe(ScarcityWorld(3, 100).observation(), True)
        assert (b.map[6, 6] == 99) == m
        assert (b.mode == 'reactive') == (h == 1)
    prev = None
    for p in LEVELS:
        w = ScarcityWorld(3, p)
        food = set(map(tuple, np.argwhere(w.grid == w.ids['food'])))
        assert prev is None or food <= prev
        prev = food
    assert not prev
    from survival_agent import run as original_run
    for m, h, mode in ((False, 1, 'reactive'), (True, 4, 'planner')):
        a = original_run(3, mode, 60)
        b = run(3, m, h, 100, 60)
        for key in ('mean_energy', 'deaths', 'process', 'cooked', 'food'):
            assert a[key] == b[key], (mode, key, a[key], b[key])
    print('PASS matched baseline, memory switch, nested scarcity')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--selftest', action='store_true')
    p.add_argument('--seeds', default='3,4,5,6,7')
    p.add_argument('--levels', default='100,75,50,25,10,0')
    p.add_argument('--steps', type=int, default=1200)
    p.add_argument('--out', default='factorial_report')
    p.add_argument('--progress', action='store_true',
                   help='additional LP controller at H4 with memory')
    a = p.parse_args()
    selftest()
    if a.selftest:
        return
    seeds = [int(x) for x in a.seeds.split(',')]
    levels = [int(x) for x in a.levels.split(',')]
    assert len(set(seeds)) == len(seeds) and len(set(levels)) == len(levels)
    assert a.steps > 0 and all(x in LEVELS for x in levels)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for percent in levels:
        for seed in seeds:
            for memory, horizon, progress in [(*c, False) for c in CELLS] + (
                    [(True, 4, True)] if a.progress else []):
                path = out / f'p{percent}_s{seed}_m{int(memory)}_h{horizon}_lp{int(progress)}_t{a.steps}.json'
                if path.exists():
                    q = json.loads(path.read_text())
                else:
                    q = run(seed, memory, horizon, percent, a.steps, progress)
                    tmp = path.with_suffix('.tmp')
                    tmp.write_text(json.dumps(q, indent=2, allow_nan=False))
                    tmp.replace(path)
                rows.append(q)
                print(json.dumps(q), flush=True)
    (out / 'summary.json').write_text(json.dumps(
        summarize(rows, seeds, levels), indent=2, allow_nan=False))
    (out / 'runs.json').write_text(json.dumps(rows, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
