"""Replay saved W4 JSON independently; never imports W4 producer."""
from __future__ import annotations
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w4_checker import verify
from eml_t2a.agpm.moser_w0_core import digest

STATES=('EXHAUSTIVE_MOTION_COVER_CERTIFIED','NOT_EXHAUSTED',
        'FINITE_CATALOG_INSUFFICIENT','EXHAUSTIVE_MOTION_COVER_CERTIFIED')
p=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'evidence/AGPM_MOSER_W4_REFERENCE_REPLAY.json'
raw=json.loads(p.read_text(encoding='utf-8'))
if type(raw) is not dict or set(raw)!={'schema','profiles','analytic_rounding_lemma_not_mechanically_formalized',
    'no_new_competitive_bound','optimal_moser_proved','machine_formally_proved'}:
    raise SystemExit('W4 aggregate fields differ')
if raw['schema']!='agpm-moser-w4-reference-replay-v1' or len(raw['profiles'])!=4 or not raw['analytic_rounding_lemma_not_mechanically_formalized'] or not raw['no_new_competitive_bound'] or raw['optimal_moser_proved'] is not False or raw['machine_formally_proved'] is not False:
    raise SystemExit('W4 illegal aggregate mathematical promotion')
for item,state in zip(raw['profiles'],STATES):
    if type(item) is not dict or set(item)!={'id','certificate','check'}:
        raise SystemExit('W4 malformed profile')
    result=verify(item['certificate'])
    if not result.accepted or item['certificate'].get('outcome')!=state or item['id']!=item['certificate']['source']['id'] or item['check']!={'accepted':result.accepted,'verdict':result.verdict,'detail':result.detail}:
        raise SystemExit('W4 independent replay failed: '+str(item.get('id'))+' '+str(result))
print('RESULT: PASS | W4 four independently reconstructed receipt profiles; NO Moser optimum proof')
print('RECEIPT_SHA256:',digest(raw))
