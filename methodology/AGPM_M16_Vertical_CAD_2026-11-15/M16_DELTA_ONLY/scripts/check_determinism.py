"""Rebuild reference data in memory; never rewrite released receipts."""
import json,sys
from pathlib import Path
root=Path(__file__).resolve().parents[2];d=root/'M16_DELTA_ONLY';sys.path.insert(0,str(d/'src'))
from agpm_m16 import producer as p, independent_checker as c
records=json.loads((d/'evidence/M16_REFERENCE_RECEIPTS.json').read_text('utf-8'))
idx=json.loads((d/'evidence/M16_CASE_INDEX.json').read_text('utf-8'))
rebuilt=[];id_rows=[]
for z in idx['records']:
    name=z['source_id'];source=json.loads((d/'fixtures'/(name.lower()+'.json')).read_text('utf-8'))
    if z['expected']=='UNKNOWN':
        try:p.produce(source)
        except p.Unknown:pass
        else:raise SystemExit('M16_UNKNOWN_SILENTLY_PROMOTED_'+name)
        id_rows.append(z);continue
    rec=p.produce(source)
    if not c.verify(rec).accepted:raise SystemExit('M16_FRESH_REJECTED_'+name)
    rebuilt.append({'source_id':name,'receipt':rec})
    if z!={'source_id':name,'expected':str(rec['result']['truth']),
            'x_cells':len(rec['proof']['x_cells']),
            'bivariate_cells':sum(len(x['cells']) for x in rec['proof']['x_cells'])}:
        raise SystemExit('M16_INDEX_MISMATCH_'+name)
    id_rows.append(z)
expected=p.canon({'schema':'agpm-m16-reference-receipts-v1','records':rebuilt})
if expected!=(d/'evidence/M16_REFERENCE_RECEIPTS.json').read_bytes():raise SystemExit('M16_CANONICAL_BYTES_CHANGED')
if p.canon({'schema':'agpm-m16-case-index-v1','records':id_rows})!=(d/'evidence/M16_CASE_INDEX.json').read_bytes():raise SystemExit('M16_CASE_INDEX_NOT_DETERMINISTIC')
print(f'M16_DETERMINISM: PASS | exact={len(rebuilt)} | UNKNOWN={len(id_rows)-len(rebuilt)} | byte-identical=true')
