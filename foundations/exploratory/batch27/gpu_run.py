import numpy as np,pathlib,subprocess,json,time,os
ROOT=pathlib.Path.home()/'yuan-foundations/batch27'
W=8192;CHUNK=65536;ROUNDS=32
def execute(seed,mode,ar,cr,steps=CHUNK,prev=None):
 args=[str(ROOT/'evolve.exe'),str(W),'2048',str(steps//2048),str(mode),str(ar),str(cr),str(seed),'run']
 if prev:args.append(str(prev))
 t=time.perf_counter();r=subprocess.run(args,cwd=ROOT,check=True,capture_output=True,text=True);sec=time.perf_counter()-t
 print(r.stdout.strip().replace('\n',' | '),'wall',round(sec,4),flush=True)
 file=ROOT/r.stdout.splitlines()[-1].strip()
 a=np.memmap(file,dtype='<u4',mode='r',shape=(584,W))
 stats=a[1:7].sum(axis=1,dtype=np.uint64).tolist()
 del a
 return file,dict(file=file.name,mode=mode,ar=ar,cr=cr,seed=seed,stats=stats,wall=sec,gpu=float(r.stdout.split('GPU seconds ')[1].split()[0]))
if __name__=='__main__':
 result=[]
 for m in (0,2,3,4):
  f,z=execute(36001,m,900,1600);result.append(z)
 (ROOT/'calibration.json').write_text(json.dumps(result))
 print([(z['mode'],z['stats'][1]/z['stats'][4],z['stats'][2]/z['stats'][5]) for z in result])
