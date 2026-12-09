"""Independent M3 replay verification; reject duplicate fields and forged evidence."""
from __future__ import annotations
import json
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.m3_checker import verify_m3_certificate


def reject_duplicates(pairs):
    obj={}
    for k,v in pairs:
        if k in obj:
            raise ValueError('duplicate JSON field: '+k)
        obj[k]=v
    return obj


def verify(path=None):
    src=Path(path) if path else ROOT/'evidence'/'AGPM_M3_REFERENCE_REPLAY.json'
    obj=json.loads(src.read_text(encoding='utf-8'),object_pairs_hook=reject_duplicates,
                   parse_constant=lambda value: (_ for _ in ()).throw(ValueError('invalid numeric token: '+value)))
    expected_flags={'no_rh_or_grh_claim':True,'no_github_actions':True,
                    'fully_formal_lean_proof':False,'equal_angle_dyadic_sectors_claimed':False,
                    'native_inner_micro_index_certified':False}
    if any(obj.get(k) is not v for k,v in expected_flags.items()):
        raise RuntimeError('provenance/methodology flags invalid')
    if obj.get('version')!='2026-11-11-m3-rational-microcells' or obj.get('source_scope')!='RATIONAL_R2_PI_MICRO_L1_SECTOR':
        raise RuntimeError('invalid source or version tag')
    cases=obj.get('cases')
    if type(cases) is not dict or type(obj.get('count')) is not int or obj['count']!=len(cases) or len(cases)<20:
        raise RuntimeError('case count mismatch / insufficient fixtures')
    statuses=set()
    for name,row in sorted(cases.items()):
        if type(name) is not str or type(row) is not dict or set(row)!={'certificate','checker_verdict'}:
            raise RuntimeError('invalid replay fixture row')
        actual=verify_m3_certificate(row['certificate'])
        if not actual.accepted or row['checker_verdict']!=actual.verdict:
            raise RuntimeError('M3 independent checker rejected '+name+': '+actual.detail)
        print(name,':',actual.verdict)
        statuses.add(actual.verdict)
    required={'ACCEPTED_M3_WITNESS_PROVED','ACCEPTED_M3_EMPTY_PROVED',
              'REJECTED_POINT_AS_NONWITNESS','UNRESOLVED_ONLY'}
    if not required.issubset(statuses):
        raise RuntimeError('required proof outcome class missing')
    print(f'ALL M3 OFFLINE RECEIPTS VERIFIED: {len(cases)} / {len(cases)}')
    return len(cases)

if __name__=='__main__':verify(sys.argv[1] if len(sys.argv)>1 else None)
