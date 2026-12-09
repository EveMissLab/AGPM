"""Check all original M16 reference receipts; does not import producer."""
from pathlib import Path
import json,sys
root=Path(__file__).resolve().parents[2];delta=root/'M16_DELTA_ONLY';sys.path.insert(0,str(delta/'src'))
from agpm_m16 import independent_checker as c
rows=json.loads((delta/'evidence/M16_REFERENCE_RECEIPTS.json').read_text('utf-8'))
if type(rows) is not dict or set(rows)!={'schema','records'} or rows['schema']!='agpm-m16-reference-receipts-v1':raise SystemExit('M16_BAD_REFERENCE_SCHEMA')
n=0;cells=0;truth_yes=0
for item in rows['records']:
    if item['source_id']!=item['receipt']['source']['source_id']:raise SystemExit('M16_SOURCE_ID_MISMATCH')
    v=c.verify(item['receipt'])
    if not v.accepted:raise SystemExit('M16_INDEPENDENT: REJECT | '+item['source_id']+' '+v.detail)
    n+=1;cells+=sum(len(x['cells']) for x in item['receipt']['proof']['x_cells'])
    truth_yes+=int(item['receipt']['result']['truth'])
print(f'M16_INDEPENDENT: PASS | receipts={n} | bivariate_cells={cells} | true={truth_yes} | exact_rational=true | general_CAD=false')
