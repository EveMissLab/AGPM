"""Offline independent M2 replay checker. Doesn't trust recorded verdicts."""
from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from eml_t2a.agpm.m2_checker import verify_bridge_certificate


def _distinct(pairs):
    out={}
    for k,v in pairs:
        if k in out:
            raise ValueError('duplicate JSON field: '+k)
        out[k]=v
    return out


def check(path=None):
    fp=Path(path) if path else ROOT/'evidence'/'AGPM_M2_REFERENCE_REPLAY.json'
    record=json.loads(fp.read_text(encoding='utf-8'), object_pairs_hook=_distinct,
                      parse_constant=lambda x: (_ for _ in ()).throw(ValueError('invalid JSON constant '+x)))
    if record.get('offline_only') is not True or record.get('no_rh_or_grh_claim') is not True:
        raise RuntimeError('offline/claim boundary metadata invalid')
    if record.get('full_formal_lean_proof') is not False or record.get('pi_transcendental_coordinate_evaluation') is not False:
        raise RuntimeError('incorrect certificate evidence level')
    cases=record.get('cases')
    if type(cases) is not dict or record.get('count') != len(cases) or len(cases)<12:
        raise RuntimeError('cases missing or count mismatch')
    statuses=set()
    for name, row in sorted(cases.items()):
        if type(row) is not dict or set(row)!= {'certificate','checker_verdict'}:
            raise RuntimeError('malformed row '+name)
        result=verify_bridge_certificate(row['certificate'])
        if not result.accepted or result.verdict != row['checker_verdict']:
            raise RuntimeError('invalid certificate '+name+': '+result.detail)
        statuses.add(result.verdict)
        print(name,':',result.verdict)
    required={'ACCEPTED_SYMBOLIC_EMPTY_PROVED', 'ACCEPTED_SYMBOLIC_FULL_PROVED',
              'ACCEPTED_SYMBOLIC_WITNESS_PROVED', 'UNRESOLVED_ONLY'}
    if not required.issubset(statuses):
        raise RuntimeError('missing expected certificate outcome classes')
    print('ALL M2 OFFLINE REPLAY CHECKS PASSED:', len(cases), '/', len(cases))
    return len(cases)


if __name__=='__main__':
    check(sys.argv[1] if len(sys.argv)>1 else None)
