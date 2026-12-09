"""Independent saved W12 reference checker, strict W11 parent check by default."""
from __future__ import annotations
from pathlib import Path
import argparse,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w12_checker import verify,digest,PARENT_SHA


def run(input_path=None,standalone=False):
    if standalone:print('PARENT: NOT ATTESTED | standalone research only')
    else:
        from run_agpm_moser_w12 import parent_gate
        parent_gate()
    p=Path(input_path) if input_path else ROOT/'evidence/AGPM_MOSER_W12_REFERENCE_REPLAY.json'
    data=json.loads(p.read_text(encoding='utf-8'))
    if (type(data) is not dict or set(data)!={'schema','parent_w11_replay_sha256','profiles',
        'finite_dictionary_total','angle_cells','no_optimum_or_competitive_bound_claim',
        'm15_native_crosscheck_executed','analytic_w3_bridge_not_lean_checked',
        'parent_attestation_embedded'}
        or data['schema']!='agpm-moser-w12-reference-replay-v1'
        or data['parent_w11_replay_sha256']!=PARENT_SHA
        or data['finite_dictionary_total']!=1089 or data['angle_cells']!=63
        or data['no_optimum_or_competitive_bound_claim'] is not True
        or data['m15_native_crosscheck_executed'] is not False
        or data['analytic_w3_bridge_not_lean_checked'] is not True
        or data['parent_attestation_embedded'] is not False
        or type(data['profiles']) is not list or len(data['profiles'])!=2):
        raise ValueError('W12 replay header invalid')
    for index,(name,budget) in enumerate((('complete_affine_translation',1089),
                                          ('budget_40_affine_translation',40))):
        row=data['profiles'][index]
        if type(row) is not dict or set(row) != {'id','certificate','check'} or row['id']!=name:
            raise ValueError('W12 replay row missing/reordered')
        cert=row['certificate'];v=verify(cert)
        if not v.accepted or cert['examined_paths']!=budget or row['check']!={
            'accepted':v.accepted,'verdict':v.verdict,'detail':v.detail}:
            raise ValueError('W12 independent profile rejected: '+v.detail)
    print('RESULT: PASS | W12 2 independently replayed affine-Cayley finite-net profiles')
    print('RECEIPT_SHA256:',digest(data))
    return data

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--receipt');p.add_argument('--standalone-smoke',action='store_true')
    a=p.parse_args();run(a.receipt,a.standalone_smoke)
