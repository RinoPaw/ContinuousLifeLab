import csv,sys,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from continuous_life.motor import *
root=Path(__file__).resolve().parent
confirm='--confirm' in sys.argv
arms=ARMS[:-1] if confirm else ARMS
seeds=range(4100,4120) if confirm else range(4400,4408)
n=len(seeds);rows=[];gates={}
lines=['# '+('Independent confirmation' if confirm else 'Stage IIIc exploratory results'),'','| Lag | Arm | Alive | Mean life | Motor/tick | Early intake/tick | Early motor/tick | Late net/tick | Wins vs fixed20 | Sign correct | Servo ticks |','|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
for lag in (0,40,100,180):
    folder=Path(f'runs/stage3c-{"confirm-" if confirm else ""}l{lag}')
    r=list(csv.DictReader((folder/'runs.csv').open()))
    assert len(r)==n*len(arms)
    assert {(int(x['seed']),x['arm']) for x in r}==set((s,a) for s in seeds for a in arms)
    for x in r:
        s=int(x['seed']);a=x['arm'];p=folder/f'{lag}_{s}_{a}.npz'
        assert hashlib.sha256(p.read_bytes()).hexdigest()==x['sha256']
        with np.load(p,allow_pickle=False) as z:
            tr=z['trace'];log=z['motor'];assert list(z['columns'])==COLS
            m=audit(tr,s,300,lag);d=dict(zip(COLS,tr.T))
            start=min(500,len(tr)//2);early=min(200,len(tr))
            m.update(late_net=np.mean(d['delivered'][start:]-env.BASAL-d['motor'][start:]),early_intake=np.mean(d['intake'][:early]),early_motor=np.mean(d['motor'][:early]))
            assert log.shape==((0,4) if a in ('fixed20','credit') else (len(tr),4))
            if len(log):
                assert np.isfinite(log).all()
                np.testing.assert_array_equal(log[:,0],np.arange(1,len(tr)+1))
                np.testing.assert_array_equal(log[:,3],d['choice']==10)
                m.update(gain=log[-1,1],sign_correct=int(log[-1,1]*(.075 if s%2==0 else -.075)>0),servo_ticks=log[:,3].sum())
            for k,v in m.items():np.testing.assert_allclose(v,float(x[k]))
        rows.append(x)
    base={x['seed']:int(x['steps']) for x in r if x['arm']=='fixed20'}
    dither={x['seed']:int(x['steps']) for x in r if x['arm']=='credit_dither'}
    for a in arms:
        z=[x for x in r if x['arm']==a];av=lambda k:np.mean([float(x[k]) for x in z])
        alive=sum(int(x['survived']) for x in z);wins=sum(int(x['steps'])>base[x['seed']] for x in z)
        gain=av('steps')-np.mean(list(base.values()));dg=av('steps')-np.mean(list(dither.values()))
        gates[lag,a]=(alive,gain,dg,wins)
        sign=sum(int(x['sign_correct'])==1 for x in z) if a not in ('fixed20','credit') else '-'
        motor=np.mean([float(x['motor'])/int(x['steps']) for x in z])
        lines.append(f"| {lag} | {a} | {alive}/{n} | {av('steps'):.2f} | {motor:.6f} | {av('early_intake'):.6f} | {av('early_motor'):.6f} | {av('late_net'):.6f} | {wins} | {sign} | {sum(int(x['servo_ticks']) for x in z)} |")
with (root/('confirmation.csv' if confirm else 'runs.csv')).open('w') as f:
    w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
lines+=['',f"{len(rows)} lives, {sum(int(x['steps']) for x in rows):,} ticks. Every raw NPZ SHA256, energy/stock/queue audit and motor log checked.",'','## Gate']
for a in (('credit_low',) if confirm else arms[1:]):
    ok=gates[0,a][0]>=(15 if confirm else 6) and sum(gates[l,a][0]>=n/2 and gates[l,a][1]>0 and (not confirm or gates[l,a][2]>0) for l in (40,100,180))>=2
    lines.append(f"- {a}: {'PASS' if ok else 'FAIL'}")
lines+=['','All comparisons finite-horizon. Late windows differ by lifetime. Raw traces on Tencent Cloud; CSV SHA256 manifest here.']
(root/('CONFIRMATION.md' if confirm else 'RESULTS.md')).write_text('\n'.join(lines)+'\n')
print('\n'.join(lines))
