"""Independent replay the persisted W7 evidence; strict canonical JSON receipt."""
from __future__ import annotations
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w7_checker import verify
from eml_t2a.agpm.moser_w0_core import digest


def run(path=None):
    target=Path(path) if path else ROOT/'evidence/AGPM_MOSER_W7_REFERENCE_REPLAY.json'
    result=json.loads(target.read_text(encoding='utf-8'))
    if (type(result) is not dict or set(result)!={'schema','profiles',
            'limited_to_pinned_eight_facet_search','global_moser_optimum_proved',
            'new_competitive_moser_bound_proved','lean_machine_checked'} or
        result['schema']!='agpm-moser-w7-reference-replay-v1' or
        result['limited_to_pinned_eight_facet_search'] is not True or
        any(result[k] is not False for k in ('global_moser_optimum_proved',
            'new_competitive_moser_bound_proved','lean_machine_checked')) or
        type(result['profiles']) is not list or len(result['profiles'])!=2):
        raise RuntimeError('W7 replay outer record invalid')
    for row in result['profiles']:
        if type(row) is not dict or set(row)!={'id','certificate','check'}:
            raise RuntimeError('W7 profile record fields invalid')
        outcome=verify(row['certificate'])
        if (not outcome.accepted or row['id']!=row['certificate']['source']['id'] or
            row['check']!={'accepted':outcome.accepted,'verdict':outcome.verdict,'detail':outcome.detail}):
            raise RuntimeError('W7 profile evidence check failed: '+row['id']+' '+str(outcome))
    print('RESULT: PASS | W7 2 independently checked receipt profiles | NO Moser optimum')
    print('RECEIPT_SHA256:',digest(result))
    return result

if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else None)
