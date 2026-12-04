from pathlib import Path
p=Path("drive_explore.py");s=p.read_text()
s=s.replace("gain=.15 if a==0 else 0. if a==1 else (1. if guess==label else -1.)","gain=.15 if a==0 else 0. if a==1 or t<1000 else (1. if guess==label else -1.)")
s=s.replace("return dict(seed=seed,difficulty=difficulty,mode=mode,steps=steps,visits=", "return dict(seed=seed,difficulty=difficulty,mode=mode,steps=steps,pre_utility_share=(np.bincount(a[96:1000],minlength=3)/904).tolist(),pre_utility_brier=check[5]['brier'][2],visits=")
s=s.replace('default="drive_pilot"','default="drive_delayed_validation"')
Path("drive_delayed.py").write_text(s)
