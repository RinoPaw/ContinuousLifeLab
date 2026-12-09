import pathlib,json,hashlib,numpy as np
import sys
root=pathlib.Path(sys.argv[1])
p=root/'batch49';q=root/'r0-a1a1-observer-20261209'
rows=[]
for seed in range(160,168):
 fs=list(p.glob(f'history_32_16_{seed}_2_4_*'))+[p/f'log_2_{seed}.bin']
 assert len(fs)==9
 for f in fs:assert f.read_bytes()==(q/f.name).read_bytes(),f.name
 a=np.fromfile(q/f'log_2_{seed}.bin',dtype='<u8').reshape(-1,8)
 b=np.fromfile(q/f'flux_2_{seed}.bin',dtype='<u8').reshape(-1,10)
 born={int(v[2]):v for v in a if v[1]!=2}
 dead={int(v[2]):int(v[0]) for v in a if v[1]==2}
 births=a[a[:,1]==1]
 assert len(b)==len(births)
 assert np.array_equal(b[:,[0,6,9,7,8]],births[:,[0,2,3,6,7]])
 for t,at,don,g,r,site,child,cg,cr,cs in b:
  d=born[int(don)]
  assert d[0]<=at<=t and at<dead.get(int(don),2**64)
  assert (int(g),int(r),int(site))==(int(d[6]),int(d[7]),int(d[3]))
 for arm,t,lo in ((0,131072,0),(0,524288,0),(1,786432,524288)):
  z=b[(b[:,0]>=lo)&(b[:,0]<t)]
  cnt=np.bincount((16*z[:,3]+z[:,7]).astype(int),minlength=256)
  ref=np.fromfile(p/f'history_32_16_{seed}_2_4_{arm}_{t}.edges',dtype='<u8').reshape(2,256)
  assert np.array_equal(cnt,ref[1])
 rows.append(dict(seed=seed,identical_files=len(fs),contributions=len(b),flux_sha256=hashlib.sha256((q/f'flux_2_{seed}.bin').read_bytes()).hexdigest()))
print(json.dumps(rows))
