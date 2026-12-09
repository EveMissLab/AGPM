"""Independent verifier for M11 fixed deterministic offline receipt bundle."""
from __future__ import annotations
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.m11_checker import verify_m11_certificate

def verify(path=None):
    p=Path(path) if path else ROOT/'evidence/AGPM_M11_REFERENCE_REPLAY.json'
    obj=json.loads(p.read_text(encoding='utf-8'))
    if type(obj) is not dict or set(obj)!=set(('schema','date','scope','rh_claim','mechanized_proof','cases')):
        raise AssertionError('M11 evidence schema wrong')
    if obj['schema']!='agpm-m11-offline-cost-aware-reference-replay-v1' or \
       obj['rh_claim'] is not False or obj['mechanized_proof'] is not False:
        raise AssertionError('M11 scope and proof governance violated')
    recs=obj['cases']
    if type(recs) is not list or len(recs)!=50:raise AssertionError('M11 case count changed')
    names=set();proof=unknown=0
    for row in recs:
        if type(row) is not dict or set(row)!=set(('id','expected_verdict','certificate')):
            raise AssertionError('bad receipt row')
        name=row['id']
        if type(name) is not str or not name or name in names:
            raise AssertionError('duplicate receipt id')
        names.add(name)
        result=verify_m11_certificate(row['certificate'])
        if not result.accepted or result.verdict!=row['expected_verdict']:
            raise AssertionError((name,result,row['expected_verdict']))
        if result.verdict=='UNRESOLVED_ONLY':unknown+=1
        else:proof+=1
        print(f'{name:40} {result.verdict}')
    print(f'ALL M11 OFFLINE RECEIPTS VERIFIED: {len(recs)} / 50; proofs={proof}; UNKNOWN={unknown}')
    return len(recs),proof,unknown
if __name__=='__main__':verify(sys.argv[1] if len(sys.argv)>1 else None)
