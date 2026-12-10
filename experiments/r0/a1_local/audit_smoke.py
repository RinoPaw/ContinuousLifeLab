"""Independent snapshot ledger and prefix audit of the frozen cloud smoke."""
from pathlib import Path
import csv,hashlib,json
import numpy as np
root=Path(__file__).resolve().parent
base=root/'sham/64_261600_N'
on=1024*4096
hashf=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
widths={'lineage.bin':8,'events.bin':8,'flux.bin':10,'binding.bin':5}
def arr(p,w):return np.fromfile(p,dtype='<u8').reshape(-1,w)
def prefix(p,w):
    x=arr(p,w)
    assert np.all(x[1:,0]>=x[:-1,0]),str(p)
    return x[x[:,0]<on]
def snapshots(d):
    rows=list(csv.DictReader((d/'run.csv').open()))
    for row in rows:
        t=int(row['t'])
        name='history_'+ '_'.join(row[k] for k in ('L','chem','seed','mode','rate','arm','t'))
        s=np.fromfile(d/(name+'.bin'),dtype='<i4').reshape(4096,11)
        b=np.fromfile(d/(name+'.bound'),dtype='<i4').reshape(4096,4)
        g=s[:,0];present=g>=0
        assert np.all((g>=-1)&(g<16)) and np.all((s[:,1]>=0)&(s[:,1]<=4))
        assert np.all(s[:,2:10]>=0) and np.all(b>=0)
        mass=s[:,2:6].sum(0)+s[:,6:10].sum(0)+b.sum(0)
        mass+=np.bincount(g[present]//4,minlength=4)+np.bincount(g[present]%4,minlength=4)
        assert mass.tolist()==[int(row['mass'+str(k)]) for k in range(4)]
        assert np.bincount(g[present],minlength=16).tolist()==[int(row['p'+str(k)]) for k in range(16)]
        energy=int(s[:,1].sum()+s[:,6:10].sum()+b.sum())
        assert energy==int(row['energy'])
        assert energy+int(row['heat'])==int(row['e0'])+int(row['feed'])
    return len(rows)
def prefix_csv(p,key,limit):
    with p.open() as f:
        return [row for row in csv.DictReader(f) if int(row[key])<=limit]
result={'base_snapshots':snapshots(base),'branches':[]}
for d in sorted((root/'branches').iterdir()):
    same=0;pre=0;pre_csv=0;pre_snap=0
    if d.name.endswith('arm0'):
        for f in sorted(base.iterdir()):
            assert hashf(f)==hashf(d/f.name),f'{d.name} {f.name}'
            same+=1
    for f,w in widths.items():
        assert np.array_equal(prefix(base/f,w),prefix(d/f,w)),(d.name,f)
        pre+=1
    for f,key,lim in [('metrics.csv','sweep',1024),('local.csv','sweep',1024),('run.csv','t',on)]:
        assert prefix_csv(base/f,key,lim)==prefix_csv(d/f,key,lim),(d.name,f)
        pre_csv+=1
    for f in base.glob('history_*'):
        if int(f.stem.split('_')[-1])<=on:
            assert hashf(f)==hashf(d/f.name),(d.name,f.name)
            pre_snap+=1
    a=json.loads((root/'audits'/(d.name+'.json')).read_text())
    result['branches'].append(dict(name=d.name,full_native_files_equal=same,event_prefixes=pre,csv_prefixes=pre_csv,snapshot_prefix_files=pre_snap,snapshot_ledgers=snapshots(d),**a))
# Preserve every existing run output as checksum manifest (no deletion).
for d in [base,*sorted((root/'branches').iterdir())]:
    m={f.name:hashf(f) for f in sorted(d.iterdir()) if f.is_file() and f.name!='manifest.json'}
    (d/'manifest.json').write_text(json.dumps(m,indent=2)+'\n')
(root/'smoke_audit.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,separators=(',',':')))
