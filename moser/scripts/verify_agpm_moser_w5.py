"""Independent replay of saved W5 receipts. W5 producer is never imported."""
from __future__ import annotations
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w5_checker import verify
from eml_t2a.agpm.moser_w3_checker import sha

STATES=('EXHAUSTIVE_INTERVAL_MOTION_COVER_CERTIFIED','NOT_EXHAUSTED',
        'FINITE_ANGLE_CATALOG_INSUFFICIENT','EXHAUSTIVE_INTERVAL_MOTION_COVER_CERTIFIED')
p=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'evidence/AGPM_MOSER_W5_REFERENCE_REPLAY.json'
raw=json.loads(p.read_text(encoding='utf-8'))
if type(raw) is not dict or set(raw)!={'schema','profiles',
    'analytic_chord_rounding_lemma_not_lean_formalized','interval_checker_is_python_not_lean',
    'no_competitive_new_bound_claim','moser_optimum_proved'}:
    raise SystemExit('W5 aggregate schema changed')
if (raw['schema']!='agpm-moser-w5-reference-replay-v1' or
    type(raw['profiles']) is not list or len(raw['profiles'])!=len(STATES) or
    raw['analytic_chord_rounding_lemma_not_lean_formalized'] is not True or
    raw['interval_checker_is_python_not_lean'] is not True or
    raw['no_competitive_new_bound_claim'] is not True or
    raw['moser_optimum_proved'] is not False):
    raise SystemExit('W5 aggregate claim not approved')
for item,state in zip(raw['profiles'],STATES):
    if type(item) is not dict or set(item)!={'id','certificate','check'}:
        raise SystemExit('malformed W5 profile')
    checked=verify(item['certificate'])
    if not checked.accepted or item['certificate'].get('outcome')!=state or item['id']!=item['certificate']['source']['id'] or item['check']!={'accepted':checked.accepted,'verdict':checked.verdict,'detail':checked.detail}:
        raise SystemExit('W5 independent replay failed: '+str(item.get('id'))+' '+str(checked))
print('RESULT: PASS | W5 four independently reconstructed polygon/angle-cell receipts; NO Moser optimum proof')
print('RECEIPT_SHA256:',sha(raw))
