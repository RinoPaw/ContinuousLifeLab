from gpu_run import *
import hashlib
out=[]
for m in (2,3):
 p=ROOT/'intervention'/f'active{m}';a=np.memmap(p/'initial.bin',dtype='<u4',mode='r',shape=(586,W));ix=np.arange(W);tag=a[7];dst=tag&63;src=(tag>>8)&63;birth=tag>>14
 orig=a[8:584].reshape(64,9,W)
 for t in (99328,106496):
  raw=[np.memmap(p/f'branch_{c}_37001_{m}_8192_{t}.bin',dtype='<u4',mode='r',shape=(586,W)) for c in (0,1,2)]
  nat=raw[0][8:584].reshape(64,9,W)
  results=[]
  for c,b in enumerate(raw):
   n=b[8:584].reshape(64,9,W)
   kept=(n[dst,3,ix]==src)&(n[dst,8,ix]==birth)
   different=(n[:,1:4]!=nat[:,1:4])
   diff_nodes=different.any(axis=1);diff_nodes[dst,ix]=False
   results.append(dict(clamp=c,applied=int(b[584].sum(dtype=np.uint64)),changed_output_updates=int(b[585].sum(dtype=np.uint64)),worlds_effect=int((b[585]>0).sum()),original_control_survives=int(kept.sum()),topology_diff_worlds=int(different.any(axis=(0,1)).sum()),other_receiver_diff_worlds=int(diff_nodes.any(axis=0).sum()),mean_different_ports=float(different.sum(axis=(0,1)).mean()),mean_links=float((b[2].astype('int64')-b[3]).mean())))
  out.append(dict(mode=m,t=t,results=results))
  print(m,t,results,flush=True)
(ROOT/'intervention_summary.json').write_text(json.dumps(out,separators=(',',':')))
