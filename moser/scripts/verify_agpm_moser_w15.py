"""Independent W15 on-disk replay; never invokes W15 producer/core."""
from __future__ import annotations
from pathlib import Path
import sys,json,argparse
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w15_checker import verify
from eml_t2a.agpm.moser_w14_checker import sha
from w15_parent_gate import check_parent

def run(path=None):
    parent=check_parent()
    target=Path(path) if path else ROOT/'evidence/AGPM_MOSER_W15_REFERENCE_REPLAY.json'
    obj=json.loads(target.read_text('utf8'))
    if type(obj) is not dict or set(obj)!={'schema','parent_w14_replay_sha256',
       'finite_dictionary_total','pairwise_excluded','joint_additional_excluded',
       'remaining_paths','profiles','native_m15_m21_checked','w3_bridge_not_lean_checked',
       'has_general_moser_optimum_proof','has_new_competitive_bound',
       'parent_attestation_embedded'}:raise RuntimeError('W15 bad receipt schema')
    if (obj['schema']!='agpm-moser-w15-reference-replay-v1' or
        obj['parent_w14_replay_sha256']!='227683b464a98f2d64a6c18a5d1e12d10e7b79230fa6828296af24e9946c004f' or
        (obj['finite_dictionary_total'],obj['pairwise_excluded'],obj['joint_additional_excluded'],obj['remaining_paths'])!=(1089,364,48,677) or
        obj['native_m15_m21_checked'] is not False or obj['w3_bridge_not_lean_checked'] is not True or
        obj['has_general_moser_optimum_proof'] is not False or obj['has_new_competitive_bound'] is not False or
        obj['parent_attestation_embedded'] is not False):
        raise RuntimeError('W15 summary inconsistent or claims too strong')
    rows=obj['profiles']
    if type(rows) is not list or len(rows)!=2 or [a['id'] for a in rows]!=['complete_joint_sample_dual','budget_40_joint_prefix']:
        raise RuntimeError('W15 mandatory profiles missing')
    for row in rows:
        if type(row) is not dict or set(row)!={'id','certificate','check'}:
            raise RuntimeError('W15 wrong profile')
        chk=verify(row['certificate'],parent)
        if not chk.accepted or row['check']!={'accepted':True,'verdict':chk.verdict,'detail':chk.detail}:
            raise RuntimeError('W15 independent proof rejected '+row['id']+' '+chk.detail)
    print('RECEIPT_SHA256:',sha(obj))
    print('RESULT: PASS | W15 2 independently replayed exact joint-source profiles; 412 pruned, 677 retained')
    return obj

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--input');a=parser.parse_args();run(a.input)
