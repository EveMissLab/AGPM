"""Read and independently replay W14 receipts from disk; do not call W14 producer."""
from __future__ import annotations
from pathlib import Path
import sys,json,argparse
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w14_checker import verify,sha
from w14_parent_gate import check_parent


def run(path=None):
    check_parent()
    p=Path(path) if path else ROOT/'evidence/AGPM_MOSER_W14_REFERENCE_REPLAY.json'
    rec=json.loads(p.read_text('utf8'))
    if type(rec) is not dict or set(rec)!={'schema','parent_w13_replay_sha256',
       'finite_dictionary_total','pruned_paths','retained_paths','profiles',
       'has_general_moser_optimum_proof','has_new_competitive_bound',
       'w3_analytic_bridge_not_lean_checked','native_m15_m20_crosscheck_invoked',
       'parent_attestation_embedded'}:raise RuntimeError('invalid W14 replay schema')
    if (rec['schema']!='agpm-moser-w14-reference-replay-v1'
        or rec['parent_w13_replay_sha256']!='a5552cd15b766227d9bf88776a9ed113e9c4b46b42086c9b91661ea6dfb498c1'
        or rec['finite_dictionary_total']!=1089 or rec['pruned_paths']!=364
        or rec['retained_paths']!=725 or type(rec['profiles']) is not list or len(rec['profiles'])!=2
        or rec['has_general_moser_optimum_proof'] is not False
        or rec['has_new_competitive_bound'] is not False
        or rec['native_m15_m20_crosscheck_invoked'] is not False
        or rec['parent_attestation_embedded'] is not False
        or rec['w3_analytic_bridge_not_lean_checked'] is not True):
        raise RuntimeError('W14 unsupported global proof claim / summary mismatch')
    for row,id in zip(rec['profiles'],['full_lipschitz_filtered_net','budget_40_lipschitz_filtered_prefix']):
        if type(row) is not dict or set(row)!={'id','certificate','check'} or row['id']!=id:
            raise RuntimeError('W14 profile order/shape altered')
        chk=verify(row['certificate'])
        if not chk.accepted or row['check']!={'accepted':True,'verdict':chk.verdict,'detail':chk.detail}:
            raise RuntimeError('W14 independent profile reject: '+id+' '+chk.detail)
    print('RECEIPT_SHA256:',sha(rec))
    print('RESULT: PASS | W14 two independently replayed exact finite-net profiles; 364 unliftable, 725 retained')
    return rec

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--input');v=a.parse_args();run(v.input)
