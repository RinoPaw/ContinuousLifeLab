"""Post-run controlled power check; not a plant-learning experiment."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from diagnostics.d31 import benchmark as b
from diagnostics.d27 import benchmark as d27
def main():
 out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False)
 rng=np.random.default_rng(314159);rows=[];N=10000;n=12
 for dx in (.0,.01,.05,.2,.4):
  truth=rng.uniform(.1,.9,N);x=dx+rng.normal(0,np.sqrt(b.VAR/n),N);y=dx*truth+rng.normal(0,np.sqrt(b.VAR/n),N)
  pilot=dx+rng.normal(0,np.sqrt(b.VAR/b.PRE),N)
  cov=(y-truth*x)**2<=b.Z**2*b.VAR*(1+truth**2)/n
  ints=[b.confidence(xx,yy,n) for xx,yy in zip(x,y)]
  narrow=np.array([len(a)==1 and w<=.25 for a,w in ints])
  # Independent pilot screen, deliberately conservative expected-width criterion.
  threshold=2*b.Z*np.sqrt(b.VAR*(1+.995**2)/n)/.25
  screen=np.abs(pilot)-b.Z*np.sqrt(b.VAR/b.PRE)>=threshold
  both=screen&narrow
  def rate(mask):return float(cov[mask].mean()) if mask.any() else -1.
  rows.append(dict(dx=dx,draws=N,coverage=cov.mean(),mean_width=np.mean([w for a,w in ints]),narrow_count=narrow.sum(),narrow_coverage=rate(narrow),pilot_screen_count=screen.sum(),pilot_screen_coverage=rate(screen),both_count=both.sum(),both_coverage=rate(both)))
 d27.save(out,'summary',rows)
 print(rows)
if __name__=='__main__':main()
