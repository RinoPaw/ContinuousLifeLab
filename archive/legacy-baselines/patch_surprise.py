from pathlib import Path
p=Path("surprise_lab.py");s=p.read_text()
i=s.index("def synthetic(");j=s.index("def offline(",i)
s=s[:i]+'''def synthetic(root):
    u=np.array([np.random.default_rng(np.random.SeedSequence([seed,999])).random(2000) for seed in range(100)])
    out=[]
    for mode in ("stationary","persistent_drop","single_failure","brief_drop","identical_rewards_other_cause"):
        p=np.full(2000,.8)
        if mode in ("persistent_drop","identical_rewards_other_cause"):p[1000:]=.2
        elif mode=="brief_drop":p[1000:1020]=.2
        r=(u<p).astype(float)
        if mode=="single_failure":r[:,1000]=0.
        rates=np.array([.2,.04,.008]);v=np.full((100,3),.5);e=np.full((100,3),.05)
        a=np.zeros((100,2000),bool)
        for t in range(2000):
            v+=rates*(r[:,t,None]-v)
            gaps=v[:,[1,2,2]]-v[:,[0,0,1]]
            a[:,t]=(t>=200)&np.any(gaps/(e+.01)>3,axis=1)
            e+=rates[[1,2,2]]*(np.abs(gaps)-e)
        early=a[:,1000:1100];hit=early.any(axis=1)
        out.append(dict(mode=mode,n=100,detection_rate=float(hit.mean()),median_delay=float(np.median(early[hit].argmax(axis=1))) if hit.any() else None,pre_alert=float(a[:,500:1000].mean()),early_alert=float(early.mean()),late_alert=float(a[:,1500:].mean())))
    (root/"synthetic.json").write_text(json.dumps(out,indent=2));print("SYNTHETIC",json.dumps(out),flush=True)
'''+s[j:];p.write_text(s)
