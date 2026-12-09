"""AGPM-M4 portable replay: independent checker validates all case receipts."""
from __future__ import annotations
from pathlib import Path
import json
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.m4_checker import verify_m4_certificate


def main(path=None):
    file=Path(path) if path else ROOT/'evidence'/'AGPM_M4_REFERENCE_REPLAY.json'
    obj=json.loads(file.read_text(encoding='utf-8'))
    if set(obj)!={'project','version','scope','no_rh_or_grh_claim','no_github_actions',
                 'fully_formal_lean_proof','native_inner_micro_index_certified','count','cases'}:
        raise RuntimeError('M4 envelope changed')
    if (obj['version']!='AGPM-M4-v0.1-2026-11-11' or
        obj['scope']!='RATIONAL_SOURCE_R2_AND_GRID_AND_PI_MICROCELLS' or
        obj['no_rh_or_grh_claim'] is not True or obj['no_github_actions'] is not True or
        obj['fully_formal_lean_proof'] is not False or
        obj['native_inner_micro_index_certified'] is not False):
        raise RuntimeError('M4 replay provenance/scope mismatch')
    if type(obj['cases']) is not dict or type(obj['count']) is not int or obj['count']!=len(obj['cases']) or obj['count']!=26:
        raise RuntimeError('M4 fixture count mismatch')
    verdicts={}
    for name,row in sorted(obj['cases'].items()):
        if type(name) is not str or type(row) is not dict or set(row)!={'certificate','checker_verdict'}:
            raise RuntimeError('noncanonical M4 case')
        got=verify_m4_certificate(row['certificate'])
        if not got.accepted or got.verdict!=row['checker_verdict']:
            raise RuntimeError(f'REJECTED {name}: {got.verdict} {got.detail}')
        verdicts[name]=got.verdict
        print(f'{name:44}: {got.verdict}')
    assert any(v=='ACCEPTED_M4_EMPTY_PROVED' for v in verdicts.values())
    assert any(v=='ACCEPTED_M4_FULL_PROVED' for v in verdicts.values())
    assert any(v=='ACCEPTED_M4_WITNESS_PROVED' for v in verdicts.values())
    assert any(v=='UNRESOLVED_ONLY' for v in verdicts.values())
    print('ALL M4 OFFLINE RECEIPTS VERIFIED:',len(verdicts),'/',obj['count'])
    return verdicts

if __name__=='__main__':main(sys.argv[1] if len(sys.argv)>1 else None)
