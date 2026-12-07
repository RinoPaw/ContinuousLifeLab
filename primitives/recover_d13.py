"""Recover D13 summary from original completed traces; no rerun."""
import pathlib,json,hashlib,sys,numpy as np
import development_d13 as c
p=pathlib.Path(sys.argv[1]);rows=[]
assert len(list(p.glob("*.npz")))==288 and not (p/"summary.json").exists()
for h in c.HAZ:
 for reg in c.REGEN:
  for s in c.SEEDS:
   for arm in c.ARMS:
    f=p/f"{arm}_s{s}_h{h}_r{reg}.npz"
    z=np.load(f);a=z["trace"];n=int(a[:,0].sum());q=a[:n];acts=q[:,2].astype(int);idx=np.arange(n);site=acts%2;pros=acts>=2
    assert a.shape==(c.T,len(c.COLS)) and n>0 and np.isfinite(a).all() and np.all(q[:,0]==1) and np.all(a[n:]==0)
    assert np.all((acts>=0)&(acts<4)) and np.array_equal(q[:,11:13],z["quality"][:n]) and np.array_equal(q[:,13:15],z["cues"][:n])
    old=np.vstack((np.ones(2),q[:-1,7:9]));stock=old+reg*(1-old);tim=np.vstack((np.zeros(2),q[:-1,9:11]));opened=tim[idx,site]>0
    assert not np.any(pros&opened)
    potential=stock[idx,site]*np.where(z["quality"][idx,site],1.,.25)
    intake=np.where(pros,0.,np.where(opened,c.HI,c.LO)*potential);cost=pros*c.PRICE
    assert np.allclose(intake,q[:,3]) and np.allclose(cost,q[:,4]) and np.array_equal(q[:,19].astype(bool),opened&~pros)
    stock[idx,site]*=np.where(pros,1.,np.where(opened,.90,.975));tim[idx[pros],site[pros]]=c.OPEN+1;tim=np.maximum(tim-1,0)
    assert np.allclose(stock,q[:,7:9]) and np.array_equal(tim,q[:,9:11])
    assert np.allclose(np.diff(np.r_[1.6,q[:,1]]),intake-c.BASAL-cost-q[:,5]) and q[:,6].max()<1e-9
    assert np.all(q[:-1,1]>0) and (n==c.T or q[-1,1]<=0)
    assert np.allclose(q[idx,15+site],potential) and np.allclose(q[idx,17+site],1.)
    assert np.isfinite(z["weights"]).all()
    m=dict(seed=s,hazard=h,regen=reg,arm=arm,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),life=n,survive=bool(n==c.T and q[-1,1]>0),final_energy=float(q[-1,1]),net=float(q[:,3].sum()-c.BASAL*n-q[:,4].sum()),intake=float(q[:,3].sum()),prospects=int(pros.sum()),prospect_rate=float(pros.mean()),open_harvest_rate=float(q[:,19].mean()),mean_stock=float(q[:,7:9].mean()),late_prospect_rate=float(pros[-min(n,800):].mean()),late_open_harvest=float(q[-min(n,800):,19].mean()))
    rows.append(m)
out={}
for h in c.HAZ:
 out[str(h)]={}
 for reg in c.REGEN:
  d=out[str(h)][str(reg)]={}
  for arm in c.ARMS:
   rr=[r for r in rows if r["hazard"]==h and r["regen"]==reg and r["arm"]==arm];assert len(rr)==12
   d[arm]={k:float(np.mean([r[k] for r in rr])) for k in rr[0] if k not in ("seed","hazard","regen","arm","sha256")}
result=dict(commit="763802699a3af2cbf0e874b4c320be9bb36fed35",seconds=None,recovered=True,terminal_sha256=hashlib.sha256((p/"terminal.log").read_bytes()).hexdigest(),rows=rows,arms=out)
(p/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False))
print("PASS",len(rows),"raw traces; alive ticks",sum(r["life"] for r in rows),"logsha",result["terminal_sha256"])
for h,rs in out.items():
 for reg,d in rs.items():
  print(h,reg,"arm survive/12 life net prospect_rate open_harvest_rate late_prospect_rate final_energy")
  for k,q in d.items():print(k,round(q["survive"]*12),*[round(q[m],6) for m in ("life","net","prospect_rate","open_harvest_rate","late_prospect_rate","final_energy")])
  rr={a:{r["seed"]:r for r in rows if r["hazard"]==float(h) and r["regen"]==float(reg) and r["arm"]==a} for a in d}
  for b in ("immediate","td0","random15","heuristic"):print("trace vs",b,"life W/T/L",*[sum(fn(rr["trace"][i]["life"],rr[b][i]["life"]) for i in rr["trace"]) for fn in (lambda a,b:a>b,lambda a,b:a==b,lambda a,b:a<b)],"net wins",sum(rr["trace"][i]["net"]>rr[b][i]["net"] for i in rr["trace"]))
