#!/usr/bin/env python3
"""Independent audit for M4 P2 coupled V1. Re-implements model from PROTOCOL.md
(no shared code with sim.c). Checks A1-A8 from run JSONs + L=2 exact kernel."""
import json, math, sys, itertools
import numpy as np

DX=[1,0,-1,0]; DY=[0,-1,0,1]
def is_mat(s): return 1<=s<=8
def is_P(s): return 1<=s<=4
def site_e(s):
    return 0.0 if is_P(s) else 0.6 if 5<=s<=8 else 0.0 if s==9 else -0.2 if s==10 else 0.0
def pair_e(a,b,d):
    if is_mat(a) and is_mat(b):
        return -0.8 if (a-1)%4==d and (b-1)%4==(d+2)%4 else -0.15
    if (is_mat(a) and b in (9,10)) or (is_mat(b) and a in (9,10)): return -0.1
    return 0.0
def energy(cfg,L):
    E=sum(site_e(s) for s in cfg)
    for y in range(L):
        for x in range(L):
            if x+1<L: E+=pair_e(cfg[y*L+x],cfg[y*L+x+1],0)
            if y+1<L: E+=pair_e(cfg[y*L+x],cfg[(y+1)*L+x],3)
    return E
def omega(cfg,L,muM,muF,muW):
    M=sum(is_mat(s) for s in cfg); NF=sum(s==9 for s in cfg); NW=sum(s==10 for s in cfg)
    return energy(cfg,L)-muM*M-muF*NF-muW*NW

def proposals(cfg,L):
    """Yield (prob, newcfg) for every proposal draw: site x act5 x sub4 x sub7,
    each equally likely; inapplicable = self-loop. Mirrors protocol menu."""
    p=1.0/(L*L*5*4*7)
    for idx in range(L*L):
        x,y=idx%L,idx//L; s=cfg[idx]
        perim = x==0 or y==0 or x==L-1 or y==L-1
        for act in range(5):
            for sub4 in range(4):
                for sub in range(7):
                    new=list(cfg)
                    if act==0:
                        nx,ny=x+DX[sub4],y+DY[sub4]
                        if s!=0 and 0<=nx<L and 0<=ny<L and cfg[ny*L+nx]==0:
                            new[idx]=0; new[ny*L+nx]=s
                    elif act==1:
                        if is_mat(s): new[idx]=(1+sub4) if is_P(s) else (5+sub4)
                    elif act==2:
                        if is_mat(s): new[idx]=s+4 if is_P(s) else s-4
                    elif act==3:
                        nx,ny=x+DX[sub4],y+DY[sub4]
                        if 0<=nx<L and 0<=ny<L:
                            t=cfg[ny*L+nx]
                            if is_P(s) and t==9: new[idx]=s+4; new[ny*L+nx]=10
                            elif 5<=s<=8 and t==10: new[idx]=s-4; new[ny*L+nx]=9
                    else:
                        if perim:
                            if sub<4 and s==0: new[idx]=1+sub
                            elif sub==4 and s==0: new[idx]=9
                            elif sub==5 and s==0: new[idx]=10
                            elif sub==6 and s!=0 and not (5<=s<=8): new[idx]=0  # A must deactivate before exit
                    yield p,tuple(new)

def check_l2(freqfile):
    L=2; muM,muF,muW=0.0,0.3,0.3
    states=list(itertools.product(range(11),repeat=4))
    index={s:i for i,s in enumerate(states)}
    om=np.array([omega(s,L,muM,muF,muW) for s in states])
    pi=np.exp(-(om-om.min())); pi/=pi.sum()
    # sparse kernel as dict of dicts; detailed balance + proposal symmetry
    max_db=0.0; max_asym=0.0
    trans={}
    for s in states:
        agg={}
        for p,new in proposals(s,L):
            agg[new]=agg.get(new,0.0)+p
        trans[s]=agg
    for s in states:
        for t,q in trans[s].items():
            if t==s: continue
            qr=trans[t].get(s,0.0)
            max_asym=max(max_asym,abs(q-qr))
            # Metropolis acceptance
            a=min(1.0,math.exp(-(omega(t,L,muM,muF,muW)-omega(s,L,muM,muF,muW))))
            ar=min(1.0,math.exp(-(omega(s,L,muM,muF,muW)-omega(t,L,muM,muF,muW))))
            max_db=max(max_db,abs(pi[index[s]]*q*a-pi[index[t]]*qr*ar))
    freq=np.loadtxt(freqfile)
    # sim freq code: code=sum g[i]*11^i  (i=0 least significant)
    mc=np.zeros(len(states))
    for code,c in enumerate(freq):
        cfg=[]; v=code
        for _ in range(4): cfg.append(v%11); v//=11
        mc[index[tuple(cfg)]]=c
    mc/=mc.sum()
    tv=0.5*np.abs(mc-pi).sum()
    return {"max_proposal_asym":max_asym,"max_db_residual":max_db,"tv_mc_vs_exact":float(tv),
            "n_states":len(states)}

def check_run(r):
    out={}
    out["A1_internal_bad_zero"]=r["ev_internal_bad"]==0
    out["A2_M"]=r["M"]==r["net_bnd_M"]; out["A2_R"]=r["R"]==r["net_bnd_R"]
    if r["L"]>2:
        out["A3_Mint"]=r["M_interior"]==r["cross_M"]
        out["A3_Rint"]=r["R_interior"]==r["cross_R"]
    out["A4_first_law"]=abs((r["E_fin"]-r["E0"])-(r["heat"]+r["work"]))<1e-9
    out["A4_dE_cum"]=abs(r["dE_cum"]-(r["E_fin"]-r["E0"]))<1e-9
    conv_net=r["conv_fwd"]-r["conv_rev"]
    out["A7_NF_acct"]=r["NF"]==r["net_bnd_F"]-conv_net
    out["A7_NW_acct"]=r["NW"]==r["net_bnd_W"]+conv_net
    # independent energy of final config
    out["E_final_recomputed"]=energy(r["final_config"],r["L"])
    out["E_final_match"]=abs(out["E_final_recomputed"]-r["E_fin"])<1e-9
    return out

if __name__=="__main__":
    runs=[json.load(open(f)) for f in sys.argv[1].split(",")]
    res={"runs":{}}
    allok=True
    for r in runs:
        key=f"L{r['L']}_muF{r['muF']}_seed{r['seed']}_obs{r['observer']}"
        c=check_run(r); res["runs"][key]=c
        allok &= all(v for k,v in c.items() if isinstance(v,bool))
    eq=[r for r in runs if r["muF"]==r["muW"] and r["L"]==8]
    dr=[r for r in runs if r["muF"]!=r["muW"] and r["L"]==8 and r["nprop"]==2000000]
    def flux_stats(rs,key_fn):
        vals=np.array([key_fn(r)/r["pb_steps"] for r in rs],dtype=float)
        return {"per_seed":vals.tolist(),"mean":float(vals.mean()),
                "se":float(vals.std(ddof=1)/math.sqrt(len(vals))) if len(vals)>1 else None}
    res["eq_conv_flux"]=flux_stats(eq,lambda r:r["conv_fwd_pb"]-r["conv_rev_pb"])
    res["eq_bndM_flux"]=flux_stats(eq,lambda r:r["bndM_pb"])
    res["eq_bndR_flux"]=flux_stats(eq,lambda r:r["bndR_pb"])
    res["drive_conv_flux"]=flux_stats(dr,lambda r:r["conv_fwd_pb"]-r["conv_rev_pb"])
    res["drive_EP_diag"]=(1.2-(-0.6))*res["drive_conv_flux"]["mean"]
    for k in ("eq_conv_flux","eq_bndM_flux","eq_bndR_flux"):
        s=res[k]; s["within_3se"]=bool(abs(s["mean"])<3*s["se"]) if s["se"] else None
    res["A6_eq_fluxes_within_3se"]=all(res[k]["within_3se"] for k in
        ("eq_conv_flux","eq_bndM_flux","eq_bndR_flux"))
    res["A7_drive_conv_positive"]=bool(res["drive_conv_flux"]["mean"]>0)
    obs=[r for r in runs if r["seed"]==301]
    if len(obs)==2:
        res["A8_observer_hash_match"]=obs[0]["evhash"]==obs[1]["evhash"]
        res["A8_final_config_match"]=obs[0]["final_config"]==obs[1]["final_config"]
    res["l2"]=check_l2("freq_l2.txt")
    res["A5_db"]=bool(res["l2"]["max_db_residual"]<1e-12 and res["l2"]["max_proposal_asym"]<1e-15)
    res["A6_tv"]=bool(res["l2"]["tv_mc_vs_exact"]<0.02)
    res["ALL_ASSERTIONS_PASS"]=bool(allok and res["A5_db"] and res["A6_tv"]
        and res["A6_eq_fluxes_within_3se"] and res["A7_drive_conv_positive"]
        and res.get("A8_observer_hash_match",False))
    print(json.dumps(res,indent=1))
    json.dump(res,open("audit_result.json","w"),indent=1)
