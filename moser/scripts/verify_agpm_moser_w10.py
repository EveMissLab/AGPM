"""Independent W10 saved-reference verifier; parent gate can run separately."""
from __future__ import annotations
from pathlib import Path
import argparse,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w10_checker import verify
from eml_t2a.agpm.moser_w10_core import digest,PARENT_SHA


def run(path=None,standalone=False):
    if not standalone:
        from run_agpm_moser_w10 import parent_gate
        parent_gate()
    else:print('PARENT: NOT ATTESTED | standalone W10 geometric receipt recheck')
    path=Path(path) if path else ROOT/'evidence/AGPM_MOSER_W10_REFERENCE_REPLAY.json'
    raw=json.loads(path.read_text(encoding='utf-8'))
    if (type(raw) is not dict or set(raw)!={'schema','parent_w9_replay_sha256','profiles',
         'finite_dictionary_total','refined_cayley_subcells','no_global_moser_optimum_claim',
         'analytic_w3_bridge_not_lean_checked','parent_attestation_stored_in_receipt'} or
        raw['schema']!='agpm-moser-w10-reference-replay-v1' or
        raw['parent_w9_replay_sha256']!=PARENT_SHA or
        raw['finite_dictionary_total']!=1089 or raw['refined_cayley_subcells']!=32 or
        raw['no_global_moser_optimum_claim'] is not True or
        raw['analytic_w3_bridge_not_lean_checked'] is not True or
        raw['parent_attestation_stored_in_receipt'] is not False or
        type(raw['profiles']) is not list or len(raw['profiles'])!=2):
        raise ValueError('W10 reference receipt header is invalid')
    for name,row in zip(('complete_32_subcell_uniform_erosion','budget_40_refined_angular_prefix'),
                        raw['profiles']):
        if type(row) is not dict or set(row)!={'id','certificate','check'} or row['id']!=name:
            raise ValueError('W10 reference profile missing or reordered')
        v=verify(row['certificate'])
        if not v.accepted or row['check']!={'accepted':v.accepted,'verdict':v.verdict,'detail':v.detail}:
            raise ValueError('W10 independent verification failed: '+str(v))
    print('RESULT: PASS | W10 two independently replayed bounded finite-net certificates')
    print('RECEIPT_SHA256:',digest(raw))
    return raw

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--receipt',default=None)
    parser.add_argument('--standalone-smoke',action='store_true',help='Skip external W9 receipt attestation')
    arg=parser.parse_args()
    run(arg.receipt,arg.standalone_smoke)
