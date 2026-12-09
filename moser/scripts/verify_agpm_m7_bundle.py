"""Standalone receipt verifier; never imports M7 candidate producer."""
from __future__ import annotations
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.m7_checker import verify_m7_certificate

def check(path=None):
    path=Path(path) if path is not None else ROOT/'evidence/AGPM_M7_REFERENCE_REPLAY.json'
    obj=json.loads(path.read_text(encoding='utf-8'))
    if type(obj) is not dict or set(obj)!={'schema','date','domain','rh_proved','mechanical_proof','cases'}:
        raise ValueError('invalid M7 evidence envelope')
    if obj['schema']!='agpm-m7-real-fiber-fixed-replay-v1' or obj['rh_proved'] is not False or obj['mechanical_proof'] is not False:
        raise ValueError('evidence tries to overstate research or proof status')
    cases=obj['cases']
    if type(cases) is not list or len(cases)!=30:raise ValueError('expected exactly 30 fixed receipts')
    seen=set();accepted=0;unresolved=0
    for row in cases:
        if type(row) is not dict or set(row)!={'id','expected_verdict','certificate'}:
            raise ValueError('invalid evidence row fields')
        name=row['id']
        if type(name) is not str or name in seen:raise ValueError('duplicate/nonstring receipt id')
        seen.add(name)
        result=verify_m7_certificate(row['certificate'])
        if not result.accepted or result.verdict!=row['expected_verdict']:
            raise AssertionError(f'{name}: expected {row["expected_verdict"]}, got {result}')
        if result.verdict=='UNRESOLVED_ONLY':unresolved+=1
        else:accepted+=1
        print(f'  {name:53s} {result.verdict}')
    print(f'ALL M7 OFFLINE RECEIPTS VERIFIED: {len(cases)} / {len(cases)}; proofs={accepted}; UNKNOWN={unresolved}')
    return len(cases),accepted,unresolved
if __name__=='__main__':check(sys.argv[1] if len(sys.argv)>1 else None)
