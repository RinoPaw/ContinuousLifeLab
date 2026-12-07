"""Replay an original 9B controller, without changing frozen code."""
from pathlib import Path
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "primitives"))
try:
    import active_duration_9b as ref
    import homeostat_9b as env
finally:
    sys.path.pop(0)
import numpy as np


def audit(trace, seed):
    """Check accounting and continuity, not policy optimality."""
    d = dict(zip(ref.COLS, np.asarray(trace).T))
    n = len(trace)
    if not 0 < n <= ref.N or not np.isfinite(trace).all():
        raise ValueError("invalid trace")
    def check(a, b, name):
        if not np.allclose(a, b, atol=1e-10, rtol=1e-8):
            raise ValueError(name)
    check(d["next_E"] - d["E"], d["intake"] - env.BASAL - d["motor"] - d["spill"] + d["deficit"], "energy ledger")
    check(d["motor"], env.COST * d["u"]**2, "motor cost")
    check(d["next_v"], .7 * d["v"] + (.075 if seed % 2 == 0 else -.075) * d["u"], "velocity")
    check(d["next_x"], (d["x"] + d["next_v"]) % env.SIZE, "position")
    for key in ("x", "v", "E", "R0", "R1"):
        check(d["next_" + key][:-1], d[key][1:], "continuity " + key)
    if (d["next_E"][:-1] <= 0).any() or (n < ref.N and d["next_E"][-1] > 0):
        raise ValueError("termination")
    if not ((d["next_E"] >= 0) & (d["next_E"] <= env.EMAX)).all():
        raise ValueError("energy bounds")
    for key in ("R0", "R1", "next_R0", "next_R1"):
        if not ((d[key] >= 0) & (d[key] <= 1)).all():
            raise ValueError("stock bounds")
    return dict(steps=n, survived=bool(n == ref.N and d["next_E"][-1] > 0), net=float(d["intake"].sum() - env.BASAL*n - d["motor"].sum()), final_energy=float(d["next_E"][-1]))


def replay(seed, tau, out, arm="fixed20"):
    if tau <= 0 or not np.isfinite(tau) or arm not in ref.ARMS:
        raise ValueError("positive stock recovery tau and valid arm required")
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    tr, bl, w, P, o, pr, truth, metrics = ref.run(seed, tau, arm)
    ledger = audit(tr, seed)
    path = out / "trace.npz"
    np.savez_compressed(path, trace=tr, blocks=bl, weights=w, cov=P,
                        query_obs=o, pred=pr, true=truth, columns=np.array(ref.COLS))
    sources = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
               for p in (ROOT/"primitives").glob("*.py")}
    result = dict(seed=seed, tau=tau, arm=arm, protocol="original-9B-replay",
                  numpy=np.__version__, metrics=metrics, audit=ledger,
                  trace_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                  reference_source_sha256=sources)
    (out/"summary.json").write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")
    return result
