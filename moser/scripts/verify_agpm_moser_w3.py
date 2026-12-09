"""Independent verification from saved W3 JSON; does not call producer."""
from __future__ import annotations
import json,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
from eml_t2a.agpm.moser_w3_checker import verify
from eml_t2a.agpm.moser_w0_core import digest
p=Path(sys.argv[1]) if len(sys.argv)>1 else root/'evidence/AGPM_MOSER_W3_REFERENCE_REPLAY.json'
receipt=json.loads(p.read_text(encoding='utf-8'))
if type(receipt) is not dict or set(receipt)!={'schema','examples','local_reproduction_required','optimal_moser_proved','contains_one_trivial_large_square_cover','no_new_competitive_bound','machine_formally_proved'}:
    raise SystemExit('W3 receipt schema failure')
if receipt['schema']!='agpm-moser-w3-reference-replay-v1' or len(receipt['examples'])!=3 or receipt['optimal_moser_proved'] is not False or receipt['no_new_competitive_bound'] is not True or receipt['machine_formally_proved'] is not False or receipt['contains_one_trivial_large_square_cover'] is not True or receipt['local_reproduction_required'] is not True:
    raise SystemExit('W3 incorrect or elevated aggregate status')
expected=['COARSE_NORMALIZED_CLASS_COVER_CERTIFIED','NOT_EXHAUSTED','INSUFFICIENT_IDENTITY_PLACEMENT']
for rec,state in zip(receipt['examples'],expected):
    if type(rec) is not dict or set(rec)!={'id','certificate','check'}:
        raise SystemExit('W3 malformed example entry')
    c=rec['certificate'];v=verify(c)
    if not v.accepted or c.get('outcome')!=state or rec['id']!=c['source']['id'] or rec['check']!={'accepted':v.accepted,'verdict':v.verdict,'detail':v.detail}:
        raise SystemExit(f'W3 independent replay rejection: {rec.get("id")} {v}')
print('RESULT: PASS | W3 3 independently replayed receipt profiles | NO optimal Moser proof')
print('RECEIPT_SHA256:',digest(receipt))
