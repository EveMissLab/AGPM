"""W13 independent saved-receipt replayer, with strict W12 parent identity."""
from __future__ import annotations
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w13_checker import verify,sha,PARENT_SHA
from w13_parent_gate import check_parent

def run(path=None,standalone=False):
    if not standalone:check_parent()
    src=Path(path) if path else ROOT/'evidence/AGPM_MOSER_W13_REFERENCE_REPLAY.json'
    obj=json.loads(src.read_text('utf8'))
    if (type(obj) is not dict or set(obj)!={'schema','parent_w12_replay_sha256',
           'profiles','finite_dictionary_total','angle_cells','has_general_moser_optimum_proof',
           'has_new_competitive_bound','w3_analytic_bridge_not_lean_checked',
           'native_m15_m18_crosscheck_invoked','parent_attestation_embedded'}
        or obj['schema']!='agpm-moser-w13-reference-replay-v1'
        or obj['parent_w12_replay_sha256']!=PARENT_SHA
        or obj['finite_dictionary_total']!=1089 or obj['angle_cells']!=65
        or obj['has_general_moser_optimum_proof'] is not False
        or obj['has_new_competitive_bound'] is not False
        or obj['w3_analytic_bridge_not_lean_checked'] is not True
        or obj['native_m15_m18_crosscheck_invoked'] is not False
        or obj['parent_attestation_embedded'] is not False):
        raise RuntimeError('W13 noncanonical reference receipt')
    rows=obj['profiles']
    if (type(rows) is not list or len(rows)!=2 or
        [v.get('id') for v in rows] != ['complete_65_piecewise_translation','budget_40_piecewise_prefix']):
        raise RuntimeError('W13 incomplete replay profiles')
    for item in rows:
        c=item['certificate'];v=verify(c)
        if not v.accepted:raise RuntimeError(v.detail)
        record=item['check']
        if (type(record) is not dict or set(record)!={'accepted','verdict','detail'}
            or record!={'accepted':v.accepted,'verdict':v.verdict,'detail':v.detail}):
            raise RuntimeError('W13 forged independent check metadata')
    print('RECEIPT_SHA256:',sha(obj))
    print('RESULT: PASS | 2 W13 independent SE2 finite-net replay profiles, NO universal optimum claim')
    return obj

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--path');p.add_argument('--standalone-smoke',action='store_true')
    a=p.parse_args();run(a.path,a.standalone_smoke)
