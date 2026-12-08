import json,hashlib,pathlib
p=pathlib.Path('.')
for src,dst,keys in [('results.json','screen_summary.json',('seed','mode','history_distance','score')),('validation.json','validation_summary.json',('seed','mode','rep','wash','shift','scores')),('fluid.json','fluid_summary.json',('seed','exchange','scores','local_dist','fluid_dist'))]:
 r=json.loads((p/src).read_text());(p/dst).write_text(json.dumps([{k:x[k] for k in keys} for x in r],separators=(',',':')))
r=json.loads((p/'results.json').read_text());(p/'candidate_metrics.json').write_text(json.dumps([x for x in r if x['seed']==72],separators=(',',':')))
for n in ['results.json','validation.json','fluid.json','cycles.json','candidate_72_local.npz','candidate_72_mobile.npz','candidate_16_local.npz','screen_summary.json','validation_summary.json','fluid_summary.json','candidate_metrics.json']:
 b=(p/n).read_bytes();print(n,len(b),hashlib.sha256(b).hexdigest())
