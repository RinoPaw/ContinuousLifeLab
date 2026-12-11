#!/usr/bin/env python3
"""P3 metrics M1-M5 + contrasts, per frozen PROTOCOL.md."""
import json, math
import numpy as np
rng=np.random.default_rng(7)
L=16; CONDS=["drive","eq","passive","noint"]; SEEDS=list(range(1001,1009))

def metrics(cfg):
    g=cfg.reshape(L,L)
    mat=(g>=1)&(g<=8); P=(g>=1)&(g<=4); A=(g>=5)&(g<=8)
    F=g==9; W=g==10
    # adjacency pairs right/down
    pairs=[]
    for (a,b,d) in [(g[:,:-1],g[:,1:],0),(g[:-1,:],g[1:,:],3)]:
        pairs.append((a.ravel(),b.ravel(),d))
    mm=0; facing=0; same=0; fw=0; pf=0
    for a,b,d in pairs:
        ma=(a>=1)&(a<=8); mb=(b>=1)&(b<=8); both=ma&mb
        mm+=both.sum()
        facing+= (both & ((a-1)%4==d) & ((b-1)%4==(d+2)%4)).sum()
        same+= (both & (((a<=4)&(b<=4))|((a>=5)&(b>=5)))).sum()
        fw+= (((a==9)&(b==10))|((a==10)&(b==9))).sum()
        pf+= ((((a>=1)&(a<=4))&(b==9))|(((b>=1)&(b<=4))&(a==9))).sum()
    nmat=mat.sum()
    perim=np.zeros((L,L),bool); perim[0,:]=perim[-1,:]=perim[:,0]=perim[:,-1]=True
    return {
      "M1_adj_per_mat": 2*mm/max(nmat,1),
      "M2_facing_frac": facing/max(mm,1),
      "M3_same_frac": same/max(mm,1),
      "M4_F_interior": F[~perim].mean(), "M4_F_perim": F[perim].mean(),
      "M4_FW_adj": fw, "PF_adj": pf,
      "frac_mat": mat.mean(), "frac_A_of_mat": A.sum()/max(nmat,1),
      "frac_F": F.mean(), "frac_W": W.mean(),
    }

def shuffle_metrics(cfg, reps=4):
    vals=[metrics(rng.permutation(cfg)) for _ in range(reps)]
    return {k: float(np.mean([v[k] for v in vals])) for k in vals[0]}

def persistence(snaps):
    out={}
    for name,mask_fn in [("mat",lambda g:(g>=1)&(g<=8)),("A",lambda g:(g>=5)&(g<=8))]:
        masks=np.array([mask_fn(s.reshape(L,L)) for s in snaps],dtype=float)
        base=masks.mean()
        for lag in (1,5,25):
            a=masks[:-lag].ravel(); b=masks[lag:].ravel()
            # excess overlap over independence baseline
            out[f"M5_{name}_lag{lag}"]=float((a*b).mean()-base*base)
    return out

per={}  # cond -> seed -> dict
for cond in CONDS:
    per[cond]={}
    for seed in SEEDS:
        snaps=np.fromfile(f"runs/{cond}_{seed}.snap",dtype=np.int32).reshape(-1,L*L)
        ms=[metrics(s) for s in snaps]
        sh=[shuffle_metrics(s) for s in snaps[::10]]
        d={k: float(np.mean([m[k] for m in ms])) for k in ms[0]}
        for k in ("M1_adj_per_mat","M2_facing_frac","M3_same_frac","M4_FW_adj"):
            d[k+"_excess"]=d[k]-float(np.mean([s[k] for s in sh]))
        d["M4_F_grad"]=d["M4_F_interior"]-d["M4_F_perim"]
        d.update(persistence(snaps))
        run=json.load(open(f"runs/{cond}_{seed}.json"))
        conv=(run["conv_fwd_pb"]-run["conv_rev_pb"])/run["pb_steps"]
        d["conv_flux"]=conv
        d["conv_per_PFadj"]=conv/max(d["PF_adj"],1)
        per[cond][seed]=d

keys=list(per["drive"][1001].keys())
summary={}
for cond in CONDS:
    summary[cond]={}
    for k in keys:
        v=np.array([per[cond][s][k] for s in SEEDS])
        summary[cond][k]={"mean":float(v.mean()),"se":float(v.std(ddof=1)/math.sqrt(len(v)))}
def contrast(a,b,k):
    v=np.array([per[a][s][k]-per[b][s][k] for s in SEEDS])  # paired seeds
    m=v.mean(); se=v.std(ddof=1)/math.sqrt(len(v))
    return {"diff":float(m),"ci95":[float(m-2.365*se),float(m+2.365*se)],
            "excludes0":bool(abs(m)>2.365*se)}
contrasts={}
for k in keys:
    contrasts[k]={f"drive-{c}":contrast("drive",c,k) for c in ("eq","passive","noint")}
res={"summary":summary,"contrasts":contrasts,"per_seed":per}
# decision rule
def ok(k,c): return contrasts[k][f"drive-{c}"]["excludes0"] and contrasts[k][f"drive-{c}"]["diff"]>0
cand_metrics=[k for k in ("M1_adj_per_mat_excess","M2_facing_frac_excess")
              if ok(k,"eq") and ok(k,"passive") and ok(k,"noint")]
persist_ok=any(ok(f"M5_{n}_lag{lag}","passive") for n in ("mat","A") for lag in (5,25))
res["decision"]={"candidate_metrics":cand_metrics,"persistence_ok":bool(persist_ok),
  "candidate_organization_signal":bool(cand_metrics and persist_ok)}
json.dump(res,open("analysis_result.json","w"),indent=1)
for k in keys:
    print(k, {c:round(summary[c][k]["mean"],4) for c in CONDS},
          {c:(round(contrasts[k][f'drive-{c}']['diff'],4),contrasts[k][f'drive-{c}']['excludes0']) for c in ("eq","passive","noint")})
print(res["decision"])
