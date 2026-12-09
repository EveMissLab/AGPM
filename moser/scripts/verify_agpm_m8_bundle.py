"""AGPM-M8 standalone proof-receipt verifier, not importing M8 producer."""
from __future__ import annotations
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.m8_checker import verify_m8_certificate

def check(path=None):
    path=Path(path) if path else ROOT/'evidence/AGPM_M8_REFERENCE_REPLAY.json'
    data=json.loads(path.read_text(encoding='utf-8'))
    if type(data) is not dict or set(data)!={'schema','date','domain','rh_proved','mechanical_proof','cases'}:
        raise ValueError('M8 evidence format mismatch')
    if (data['schema']!='agpm-m8-fm-fixed-replay-v1' or
        data['rh_proved'] is not False or data['mechanical_proof'] is not False):
        raise ValueError('unsupported M8 evidence / theorem-status assertion')
    cases=data['cases']
    if type(cases) is not list or len(cases)!=30:
        raise ValueError('M8 expects exactly 30 fixed independent receipts')
    seen=set();proved=unknown=0
    for row in cases:
        if type(row) is not dict or set(row)!={'id','expected_verdict','certificate'}:
            raise ValueError('M8 evidence row malformed')
        if type(row['id']) is not str or row['id'] in seen:raise ValueError('nonunique receipt id')
        seen.add(row['id'])
        result=verify_m8_certificate(row['certificate'])
        if not result.accepted or result.verdict!=row['expected_verdict']:
            raise AssertionError(f"{row['id']}: {result} != {row['expected_verdict']}")
        proved+=result.verdict!='UNRESOLVED_ONLY';unknown+=result.verdict=='UNRESOLVED_ONLY'
        print(f" {row['id']:51s}: {result.verdict}")
    print(f'ALL M8 OFFLINE RECEIPTS VERIFIED: {len(cases)} / {len(cases)}; proof results={proved}, UNKNOWN={unknown}')
    return len(cases),proved,unknown
if __name__=='__main__':check(sys.argv[1] if len(sys.argv)>1 else None)
