from gpu_run import *
import sys
def prepare(arm):
 p=ROOT/'formal'/arm;z=json.loads((p/'results.json').read_text())[-1]
 a=np.fromfile(p/z['file'],dtype='<u4').reshape(584,W)
 b=np.zeros((586,W),dtype='<u4');b[:584]=a
 n=b[8:584].reshape(64,9,W);rng=np.random.default_rng(37001)
 eligible=n[:,3,:]<64
 ranks=np.where(eligible,rng.random((64,W)),-1)
 dst=ranks.argmax(axis=0);ix=np.arange(W);src=n[dst,3,ix];birth=n[dst,8,ix]
 good=eligible.any(axis=0);assert np.all(birth[good]<2**18)
 b[7]=np.where(good,(birth<<14)|(src<<8)|(2<<6)|dst,0)
 assert np.all((b[7,good]>>14)==birth[good])
 dest=ROOT/'intervention'/arm;dest.mkdir(parents=True,exist_ok=True)
 b.tofile(dest/'initial.bin');b[:,:129].copy().tofile(dest/'smoke.bin')
 return dest,int(arm[-1]),int(good.sum())
def run(arm):
 dest,m,good=prepare(arm)
 print(arm,'targeted',good,flush=True)
 for w,steps,test,src in [(129,1024,'test','smoke.bin'),(W,1024,'run','initial.bin')]:
  for clamp in (0,1,2):
   args=[str(ROOT/'branch.exe'),str(w),'1024',str(steps//1024),str(m),'900','1600','37001',test,str(dest/src),str(clamp)]
   r=subprocess.run(args,cwd=ROOT,check=True,capture_output=True,text=True)
   print(r.stdout.strip().replace('\n',' | '),flush=True)
   f=ROOT/r.stdout.splitlines()[-1].strip();f.replace(dest/f.name)
   if w==W:
    args[3]='7';args[9]=str(dest/f.name)
    r=subprocess.run(args,cwd=ROOT,check=True,capture_output=True,text=True)
    print(r.stdout.strip().replace('\n',' | '),flush=True)
    f=ROOT/r.stdout.splitlines()[-1].strip();f.replace(dest/f.name)
if __name__=='__main__':
 for arm in sys.argv[1:]:run(arm)
