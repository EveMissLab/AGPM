"""Independently replay W8 saved reference receipts (not by re-running producer)."""
from __future__ import annotations
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w8_checker import verify
from eml_t2a.agpm.moser_w0_core import digest

STATES=('CERTIFIED_RATIONAL_NORMAL_TILT_GRID_STOP','CERTIFIED_RATIONAL_NORMAL_TILT_BUDGETED_DESCENT')
PARENT_DIGEST='c4a78d19abb1035534eec6d2e50769738ff7c208055dd496f3449e16a78412b3'

def run(target=None):
    path=Path(target) if target else ROOT/'evidence/AGPM_MOSER_W8_REFERENCE_REPLAY.json'
    rec=json.loads(path.read_text(encoding='utf-8'))
    if (type(rec) is not dict or set(rec)!={'schema','pinned_w7_replay_sha256','profiles',
            'rational_signed_normal_grid_only','global_moser_optimum_proved',
            'continuous_local_optimum_proved','new_competitive_moser_bound_proved','lean_machine_checked'}
        or rec['schema']!='agpm-moser-w8-reference-replay-v1'
        or rec['pinned_w7_replay_sha256']!=PARENT_DIGEST
        or rec['rational_signed_normal_grid_only'] is not True
        or any(rec[k] is not False for k in ('global_moser_optimum_proved',
                  'continuous_local_optimum_proved','new_competitive_moser_bound_proved','lean_machine_checked'))
        or type(rec['profiles']) is not list or len(rec['profiles'])!=2):
        raise RuntimeError('W8 outer replay schema invalid')
    for item,wanted in zip(rec['profiles'],STATES):
        if type(item) is not dict or set(item)!={'id','certificate','check'}:
            raise RuntimeError('invalid W8 profile fields')
        verdict=verify(item['certificate'])
        if (not verdict.accepted or item['certificate']['outcome']!=wanted or
            item['id']!=item['certificate']['source']['id'] or
            item['check']!={'accepted':verdict.accepted,'verdict':verdict.verdict,'detail':verdict.detail}):
            raise RuntimeError('W8 independent replay failed: '+str(verdict))
    print('RESULT: PASS | W8 2 independently replayed exact normal-tilt profiles; NO optimal Moser proof')
    print('RECEIPT_SHA256:',digest(rec))
    return rec

if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else None)
