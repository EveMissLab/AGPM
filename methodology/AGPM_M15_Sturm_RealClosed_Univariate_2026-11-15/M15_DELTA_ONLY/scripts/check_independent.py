from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[2];D=R/'M15_DELTA_ONLY'
sys.path.insert(0,str(D/'src'))
from agpm_m15.independent_checker import verify
raw=json.loads((D/'evidence'/'M15_REFERENCE_RECEIPTS.json').read_text('utf-8'))
if raw['schema']!='agpm-m15-reference-suite-v1' or len(raw['receipts'])!=30:raise SystemExit('M15_REFERENCE_SCHEMA_INVALID')
names=set();roots=0
for rec in raw['receipts']:
    check=verify(rec)
    if not check.accepted:raise SystemExit('M15_INDEPENDENT REJECTED '+str(rec['source'].get('source_id'))+' '+check.detail)
    key=rec['source']['source_id']
    if key in names:raise SystemExit('M15_DUPLICATE_SOURCE_ID')
    names.add(key);roots+=len(rec['proof']['root_intervals'])
for path in (D/'fixtures').glob('*.json'):
    item=json.loads(path.read_text('utf-8'))
    if item['source']['source_id'] not in names:raise SystemExit('M15_SOURCE_FIXTURE_NOT_IN_CERTIFICATES')
    row=next(c for c in raw['receipts'] if c['source']['source_id']==item['source']['source_id'])
    if row['source']!=item['source'] or row['result']['truth']!=item['expected_truth']:
        raise SystemExit('M15_SOURCE_FIXTURE_MISMATCH')
if len(list((D/'fixtures').glob('*.json')))!=30:raise SystemExit('M15_REFERENCE_MISSING')
print(f'M15_INDEPENDENT: PASS | receipts=30 | sources=30 | verified isolated roots={roots} | standard-library rational-only | general_QE=false')
