"""Independent saved W11 reference verifier (with optional strict W10 parent gate)."""
from __future__ import annotations
from pathlib import Path
import argparse,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w11_checker import verify
from eml_t2a.agpm.moser_w11_core import digest,PARENT_SHA


def run(path=None,standalone=False):
    if standalone:print('PARENT: NOT ATTESTED | W11 reference-only smoke replay')
    else:
        from run_agpm_moser_w11 import parent_gate
        parent_gate()
    source=Path(path) if path else ROOT/'evidence/AGPM_MOSER_W11_REFERENCE_REPLAY.json'
    doc=json.loads(source.read_text(encoding='utf8'))
    if (type(doc) is not dict or set(doc)!= {
        'schema','parent_w10_replay_sha256','profiles','finite_dictionary_total',
        'cayley_cells','no_global_moser_optimum_claim','native_m15_checker_executed',
        'analytic_w3_bridge_not_lean_checked','parent_attestation_embedded'} or
        doc['schema']!='agpm-moser-w11-reference-replay-v1' or
        doc['parent_w10_replay_sha256']!=PARENT_SHA or
        doc['finite_dictionary_total']!=1089 or doc['cayley_cells']!=61 or
        doc['no_global_moser_optimum_claim'] is not True or
        doc['native_m15_checker_executed'] is not False or
        doc['analytic_w3_bridge_not_lean_checked'] is not True or
        doc['parent_attestation_embedded'] is not False or
        type(doc['profiles']) is not list or len(doc['profiles'])!=2):
        raise ValueError('invalid W11 reference header')
    for name,row in zip(('complete_61_cayley_quadratic','budget_40_cayley_quadratic'),doc['profiles']):
        if type(row) is not dict or set(row)!= {'id','certificate','check'} or row['id']!=name:
            raise ValueError('missing/reordered W11 profile')
        result=verify(row['certificate'])
        if not result.accepted or row['check']!={'accepted':result.accepted,'verdict':result.verdict,'detail':result.detail}:
            raise ValueError(f'W11 independent receipt rejected: {result}')
    print('RESULT: PASS | W11 2 independent exact quadratic interval profiles; finite-net only')
    print('RECEIPT_SHA256:',digest(doc))
    return doc

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--receipt');p.add_argument('--standalone-smoke',action='store_true')
    arg=p.parse_args();run(arg.receipt,arg.standalone_smoke)
