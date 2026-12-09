import json,sys
from pathlib import Path
p=Path(sys.argv[1]);m=json.loads(p.read_text());n=0
for L,s,w in m['runs']:
 if not w:continue
 a=m['hashes'][f'{L}_{s}_{w}'];b=m['hashes'][f'{L}_{s}_0']
 for t in (0,128,512):
  for ext in ('bin','edges'):
   key=f'history_{L}_16_{s}_2_4_0_{t*L*L}.{ext}'
   assert a[key]==b[key],(L,s,w,key);n+=1
assert n==288;print('pair prefix hash comparisons',n)
