"""Replay W9 saved receipt, recompute both profile certificates, no network."""
from __future__ import annotations
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w9_checker import verify
from eml_t2a.agpm.moser_w9_core import PARENT_REPLAY_SHA
from eml_t2a.agpm.moser_w0_core import digest


def run(path=None):
    src=Path(path) if path else ROOT/'evidence/AGPM_MOSER_W9_REFERENCE_REPLAY.json'
    obj=json.loads(src.read_text(encoding='utf-8'))
    keys={'schema','parent_w8_replay_sha256','profiles','finite_dictionary_total',
          'finite_candidate_catalog_size','unrestricted_angle_search_proved',
          'global_moser_optimum_proved','competitive_new_moser_bound_proved',
          'lean_machine_checked'}
    if (type(obj) is not dict or set(obj)!=keys or
        obj['schema']!='agpm-moser-w9-reference-replay-v1' or
        obj['parent_w8_replay_sha256']!=PARENT_REPLAY_SHA or
        obj['finite_dictionary_total']!=1089 or obj['finite_candidate_catalog_size']!=17 or
        any(obj[x] is not False for x in (
            'unrestricted_angle_search_proved','global_moser_optimum_proved',
            'competitive_new_moser_bound_proved','lean_machine_checked')) or
        type(obj['profiles']) is not list or len(obj['profiles'])!=2):
        raise RuntimeError('W9 reference receipt header invalid')
    expected=['complete_joint_catalog','budget_4_joint_catalog']
    for id_,row in zip(expected,obj['profiles']):
        if type(row) is not dict or set(row)!={'id','certificate','check'} or row['id']!=id_:
            raise RuntimeError('missing or reordered W9 profile')
        v=verify(row['certificate'])
        if not v.accepted or row['check']!={'accepted':v.accepted,'verdict':v.verdict,'detail':v.detail}:
            raise RuntimeError('W9 stored certificate failed independent recheck: '+str(v))
    print('RESULT: PASS | W9 2 independently replayed finite-catalog profiles; NO optimal Moser proof')
    print('RECEIPT_SHA256:',digest(obj))
    return obj

if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else None)
