"""Offline AGPM-M9 receipt checker, no import of producer."""
from __future__ import annotations
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.m9_checker import verify_m9_certificate

def check(path=None):
    file=Path(path) if path else ROOT/'evidence/AGPM_M9_REFERENCE_REPLAY.json'
    data=json.loads(file.read_text(encoding='utf-8'))
    if type(data) is not dict or set(data)!={'schema','date','scope','mechanical_proof','rh_proved','cases'}:
        raise ValueError('M9 replay top-level schema mismatch')
    if (data['schema']!='agpm-m9-two-real-fibers-fixed-replay-v1'
        or data['scope']!='FINITE_TWO_REAL_FIBERS_RATIONAL_AFFINE'
        or data['rh_proved'] is not False or data['mechanical_proof'] is not False):
        raise ValueError('unsupported M9 replay claim')
    rows=data['cases']
    if type(rows) is not list or len(rows)!=42:
        raise ValueError('M9 expects 42 fixed replay cases')
    seen=set();proven=unknown=0
    for item in rows:
        if type(item) is not dict or set(item)!={'id','expected_verdict','certificate'}:
            raise ValueError('bad M9 replay row')
        label=item['id']
        if type(label) is not str or label in seen:
            raise ValueError('duplicate or invalid case id')
        seen.add(label)
        result=verify_m9_certificate(item['certificate'])
        if not result.accepted or result.verdict!=item['expected_verdict']:
            raise AssertionError(f'{label}: {result} != {item["expected_verdict"]}')
        proven+=result.verdict!='UNRESOLVED_ONLY'
        unknown+=result.verdict=='UNRESOLVED_ONLY'
        print(f'{label:48s} {result.verdict}')
    print(f'ALL M9 OFFLINE RECEIPTS VERIFIED: {len(rows)} / {len(rows)}; scoped proofs={proven}; UNKNOWN={unknown}')
    return len(rows),proven,unknown

if __name__=='__main__':check(sys.argv[1] if len(sys.argv)>1 else None)
