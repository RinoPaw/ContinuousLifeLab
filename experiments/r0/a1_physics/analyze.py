import csv,json,sys,statistics as st
from pathlib import Path
p=Path(sys.argv[1]);m=json.loads((p/"complete.json").read_text());assert len(m["runs"])==80 and len(m["masks"])==16 and m["sweeps"]==2048
rows=[]
for L,s,arm in m["runs"]:
 d=p/f"{L}_{s}_{arm}";r=[{k:int(v) for k,v in x.items()} for x in csv.DictReader((d/"metrics.csv").open())];assert [x["sweep"] for x in r]==list(range(0,2049,16))
 for x in r:
  assert x["binds"]==x["releases"]+x["forced"]+x["brelax"]+x["bound"]
  assert x["firstbound"]==x["usedbound"]+x["relaxedbound"]+x["ever_mobile"]+x["bound"]
  assert x["bound"]<=2*x["capacity_sites"]
 for x in csv.DictReader((d/"run.csv").open()):assert int(x["energy"])+int(x["heat"])==int(x["e0"])+int(x["feed"])
 b,e=r[96],r[-1];delta={k:e[k]-b[k] for k in e};z=r[96:];N=L*L
 def ratio(a,b):return a/b if b else None
 rows.append(dict(L=L,seed=s,arm=arm,**{k:delta[k] for k in ("birth","activation","feed","death","binds","usedbound","firstbound","relaxedbound","episodes","duration","age","moves","rejects")},mobile=st.mean(x["mobile"]/N for x in z),bound=st.mean(x["bound"]/N for x in z),occupancy=st.mean(x["occupancy"]/N for x in z),capacity=st.mean(x["capacity_sites"]/N for x in z),variance=st.mean(x["mobile_sq"]/N-(x["mobile"]/N)**2 for x in z),birth_per_site_sweep=delta["birth"]/(512*N),birth_per_activation=ratio(delta["birth"],delta["activation"]),birth_per_feed=ratio(delta["birth"],delta["feed"]),episode_sweeps=ratio(delta["duration"],delta["episodes"]*N),age_sweeps=ratio(delta["age"],delta["birth"]*N),ever_bound_fate=dict(produced=e["usedbound"],relaxed=e["relaxedbound"],remaining=e["ever_mobile"]+e["bound"],total=e["firstbound"]),rejection=ratio(delta["rejects"],delta["moves"])))
groups=[]
for L in (32,64):
 for arm in ("N","P","B","R","BR"):
  z=[r for r in rows if r["L"]==L and r["arm"]==arm]
  groups.append(dict(L=L,arm=arm,**{k:st.mean(r[k] for r in z) for k in ("mobile","bound","occupancy","capacity","variance","birth_per_site_sweep","birth_per_activation","birth_per_feed","age_sweeps","rejection")},episode_sweeps=st.mean(r["episode_sweeps"] for r in z) if arm in ("P","B","BR") else None))
contrast=[]
for L in (32,64):
 for s in range(261200,261208):
  z={r["arm"]:r for r in rows if r["L"]==L and r["seed"]==s}
  contrast.append(dict(L=L,seed=s,**{k:{"B_minus_P":z["B"][k]-z["P"][k],"interaction":z["BR"][k]-z["B"][k]-z["R"][k]+z["N"][k]} for k in ("birth_per_site_sweep","birth_per_activation","birth_per_feed","occupancy","variance")}))
(p/"summary.json").write_text(json.dumps(dict(rows=rows,groups=groups,contrasts=contrast),indent=2));print(json.dumps(groups))
