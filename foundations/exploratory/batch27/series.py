from gpu_run import *
import sys
def series(arm):
 active=int(arm[-1]);mode=active if arm.startswith('active') else 0
 cal=json.loads((ROOT/'calibration.json').read_text())
 z=next(z for z in cal if z['mode']==active)
 ar,cr=(900,1600) if mode else (round(10000*z['stats'][1]/z['stats'][4]),round(10000*z['stats'][2]/z['stats'][5]))
 dest=ROOT/'formal'/arm;dest.mkdir(parents=True,exist_ok=True)
 prev=None;results=[]
 for steps in (32768,8192,8192,8192,8192,8192,8192,8192,8192):
  f,z=execute(36002,mode,ar,cr,steps,prev)
  prev=dest/f.name;f.replace(prev);results.append(z)
 (dest/'results.json').write_text(json.dumps(results,separators=(',',':')))
 print(arm,'total GPU',sum(z['gpu'] for z in results),'wall',sum(z['wall'] for z in results),flush=True)
if __name__=='__main__':
 for arm in sys.argv[1:]:series(arm)
