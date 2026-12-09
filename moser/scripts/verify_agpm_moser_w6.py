"""Independently rebuild every W6 bisection and nested W5/M1 certificate."""
from __future__ import annotations
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w6_checker import verify
from eml_t2a.agpm.moser_w3_checker import sha

STATES=('CERTIFIED_FIXED_CATALOG_DYADIC_THRESHOLD',
        'CERTIFIED_AREA_IMPROVEMENT_GRID_INCOMPLETE')
p=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'evidence/AGPM_MOSER_W6_REFERENCE_REPLAY.json'
r=json.loads(p.read_text(encoding='utf-8'))
if (type(r) is not dict or set(r)!={'schema','profiles',
         'maximality_only_in_pinned_fixed_catalog_dyadic_scale','new_competitive_bound_claimed',
         'optimal_moser_proved','lean_machine_checked'} or
        r['schema']!='agpm-moser-w6-reference-replay-v1' or
        r['maximality_only_in_pinned_fixed_catalog_dyadic_scale'] is not True or
        r['new_competitive_bound_claimed'] is not False or
        r['optimal_moser_proved'] is not False or r['lean_machine_checked'] is not False or
        type(r['profiles']) is not list or len(r['profiles'])!=len(STATES)):
    raise SystemExit('W6 aggregate schema/status rejected')
for row,state in zip(r['profiles'],STATES):
    if type(row) is not dict or set(row)!={'id','certificate','check'}:
        raise SystemExit('malformed W6 profile')
    v=verify(row['certificate'])
    if (not v.accepted or row['certificate']['outcome']!=state or
            row['id']!=row['certificate']['source']['id'] or
            row['check']!={'accepted':v.accepted,'verdict':v.verdict,'detail':v.detail}):
        raise SystemExit('W6 independent replay failed: '+str(row.get('id'))+' '+str(v))
print('RESULT: PASS | W6 source, monotone dyadic search, exact areas and nested W5 independent receipts; NO optimum claim')
print('RECEIPT_SHA256:',sha(r))
