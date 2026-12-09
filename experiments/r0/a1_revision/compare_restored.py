import sys,json,csv,hashlib
from pathlib import Path
p=Path(sys.argv[1]);m=json.loads((p/'complete.json').read_text());assert len(m['runs'])==72
rows=[]
for L,s,w in m['runs']:
 if not w:continue
 d=p/f'{L}_{s}_{w}';sh=p/f'{L}_{s}_0'
 def series(d):
  return {int(r['sweep']):{k:int(v) for k,v in r.items()} for r in csv.DictReader((d/'local.csv').open()) if int(r['width'])==w}
 a,b=series(d),series(sh)
 def st(r):return sum(r[f'v{k}'] for k in range(4))
 base=st(a[512]);ts=[t for t in range(512,1537,16) if t+64<=1536 and base>0 and all(st(a[j])<=.2*base for j in range(t,t+65,16))]
 assert all(a[t]==b[t] for t in range(0,513,16))
 rows.append(dict(L=L,seed=s,width=w,onset=ts[0]-512 if ts else None,base=base,end=st(a[1536]),sham_end=st(b[1536]),birth=a[1536]['assembly']-a[512]['assembly'],sham_birth=b[1536]['assembly']-b[512]['assembly'],recovery_birth=a[2048]['assembly']-a[1536]['assembly'],sham_recovery_birth=b[2048]['assembly']-b[1536]['assembly'],final=st(a[2048]),sham_final=st(b[2048]),imports=a[1536]['imports']-a[512]['imports'],exports=a[1536]['exports']-a[512]['exports'],quench=a[1536]['quench']-a[512]['quench']))
summary={}
for w in (8,16):
 z=[r for r in rows if r['width']==w];summary[str(w)]={k:sum(r[k] for r in z) for k in ('base','end','sham_end','birth','sham_birth','recovery_birth','sham_recovery_birth','final','sham_final','imports','exports','quench')}
 summary[str(w)]['depleted']=sum(r['onset'] is not None for r in z)
out=dict(rows=rows,pooled=summary,manifest_sha256=hashlib.file_digest((p/'complete.json').open('rb'),'sha256').hexdigest())
(p/'restored_summary.json').write_text(json.dumps(out,indent=2));print(json.dumps(summary));print(out['manifest_sha256'])
