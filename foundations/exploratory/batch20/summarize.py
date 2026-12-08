import json,pathlib,hashlib,collections
p=pathlib.Path.home()/'yuan-foundations/batch20'
r=json.loads((p/'verified_terms.json').read_text());m={x['id']:tuple(x['poly']) for x in r};l=json.loads((p/'lineage.json').read_text())
for mode in ('local','closed'):
 z=[x for x in l if x['path'].endswith('_'+mode)]
 different=[e for x in z for e in x['child'] if all(m[e['product']]!=m[y] for y in (e['a'],e['b']) if y in m)]
 print(mode,'distinct-parent mapping children',len(different))
 for e in different[:2]:print(m[e['product']],[(m[y] if y in m else y) for y in (e['a'],e['b'])],e['t'])
 for a in z:
  if a['final']:print('candidate final',[(i,m[i],n) for i,n in a['final'].items()])
x=json.loads((p/'extension_results.json').read_text())
for mode in ('native','new_context'):
 z=[v for v in x if v['mode']==mode]
 print(mode,'uses',sum(sum(v['old_uses'].values()) for v in z),'products',sum(v['old_products'] for v in z),'retention',sum(v['active_retained']+v['residue_retained'] for v in z))
a=json.loads((p/'assay.json').read_text())
print('original any numeric',sum(any(v is not None for v in x['numeric']) for x in a),'all reductions NULL',sum(all(v is None for v in x['profile']) for x in a))
for name in ('assay.json','pool_summary.json','material_results.json','material_assay.json','small_results.json','small_assay.json','verified_terms.json','lineage.json','extension_results.json','extension_assay.json','small_22006_local/world6','small_22006_local/world6.residue'):
 b=(p/name).read_bytes();print(name,len(b),hashlib.sha256(b).hexdigest())
