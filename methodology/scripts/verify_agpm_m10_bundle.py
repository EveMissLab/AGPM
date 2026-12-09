"""Independently verify every M10 offline JSON receipt; never trust producer."""
from __future__ import annotations
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.m10_checker import verify_m10_certificate

def verify(path=None):
    src=Path(path) if path else ROOT/'evidence/AGPM_M10_REFERENCE_REPLAY.json'
    data=json.loads(src.read_text(encoding='utf-8'))
    if type(data) is not dict or set(data)!={'schema','date','scope','rh_claim','mechanized_proof','cases'}:
        raise ValueError('unexpected replay container fields')
    if data['schema']!='agpm-m10-finite-multifiber-reference-replay-v1' or \
       data['scope']!='BOUNDED_RATIONAL_AFFINE_2_TO_4_REAL_FIBERS' or \
       data['rh_claim'] is not False or data['mechanized_proof'] is not False:
        raise ValueError('unsupported replay claims')
    if type(data['cases']) is not list or len(data['cases'])!=55:
        raise ValueError('unexpected M10 evidence case count')
    seen=set();proof=unknown=0
    for row in data['cases']:
        if type(row) is not dict or set(row)!={'id','expected_verdict','certificate'}:
            raise ValueError('record not canonical')
        name=row['id']
        if type(name) is not str or name in seen:raise ValueError('duplicate or malformed case id')
        seen.add(name)
        checked=verify_m10_certificate(row['certificate'])
        if not checked.accepted or checked.verdict!=row['expected_verdict']:
            raise AssertionError(f'{name}: {checked} != {row["expected_verdict"]}')
        if checked.verdict=='UNRESOLVED_ONLY':unknown+=1
        else:proof+=1
    print(f'ALL M10 OFFLINE RECEIPTS VERIFIED: {len(seen)}/{len(data["cases"])}; scoped proof={proof}; UNKNOWN={unknown}')
    return len(seen),proof,unknown
if __name__=='__main__':verify(sys.argv[1] if len(sys.argv)>1 else None)
