"""Independently verify all exact rational M14 fixtures and evidence index."""
from pathlib import Path
import hashlib
import json
import sys
ROOT=Path(__file__).resolve().parents[2]
DELTA=ROOT/'M14_DELTA_ONLY'
sys.path.insert(0,str(DELTA/'src'))
from agpm_m14.independent_checker import check


def run():
    ref=json.loads((DELTA/'evidence'/'M14_REFERENCE_RECEIPTS.json').read_text('utf8'))
    if type(ref) is not dict or set(ref)!= {'schema','cases','rh_proved','complete_solve'}:
        raise ValueError('INDEX_SCHEMA')
    if ref['schema']!='agpm-m14-fixture-index-v1' or ref['rh_proved'] is not False or ref['complete_solve'] is not False:
        raise ValueError('INDEX_CLAIM')
    if type(ref['cases']) is not list or len(ref['cases'])!=12:raise ValueError('INDEX_COUNT')
    expected={str(p.relative_to(DELTA)).replace('\\','/') for p in (DELTA/'fixtures').glob('*.json')}
    seen=set();counts={}
    for row in ref['cases']:
        if type(row) is not dict or set(row)!= {'name','mode','file','source_sha256','file_sha256'}:raise ValueError('INDEX_ROW')
        path=row['file']
        if type(path) is not str or path not in expected or path in seen:
            raise ValueError('INDEX_PATH_DUP_OR_MISSING')
        seen.add(path)
        b=(DELTA/path).read_bytes()
        if hashlib.sha256(b).hexdigest()!=row['file_sha256']:raise ValueError('FIXTURE_FILE_SHA')
        obj=json.loads(b.decode('utf-8'))
        if type(obj) is not dict or set(obj)!= {'source','receipt'}:raise ValueError('FIXTURE_FIELDS')
        if row['mode']!=obj['receipt']['mode'] or row['source_sha256']!=obj['receipt']['source_sha256']:
            raise ValueError('INDEX_SOURCE_MODE')
        result=check(obj['source'],obj['receipt'])
        if not result.accepted:raise ValueError('CERT_REJECTED:'+path+':'+result.reason)
        counts[row['mode']]=counts.get(row['mode'],0)+1
    if seen!=expected:raise ValueError('INDEX_INCOMPLETE')
    print('M14_INDEPENDENT: PASS | cases=12 | mode_counts='+json.dumps(counts,sort_keys=True)+' | exact_rational=true | RH=false | QE=false')
    return len(seen)
if __name__=='__main__':run()
