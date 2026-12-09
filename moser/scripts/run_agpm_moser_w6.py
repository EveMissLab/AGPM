"""AGPM-Moser W6: issue and check two exact-area search profiles."""
from __future__ import annotations
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w6_prover import issue
from eml_t2a.agpm.moser_w6_checker import verify
from eml_t2a.agpm.moser_w0_core import digest

STATES=('CERTIFIED_FIXED_CATALOG_DYADIC_THRESHOLD',
        'CERTIFIED_AREA_IMPROVEMENT_GRID_INCOMPLETE')

def run(output=None):
    data=json.loads((ROOT/'examples/agpm_moser_w6_homothetic_cases.json').read_text(encoding='utf-8'))
    if (type(data) is not dict or set(data)!={'schema','cases'} or
            data['schema']!='agpm-moser-w6-examples-v1' or type(data['cases']) is not list or
            len(data['cases'])!=len(STATES)):
        raise RuntimeError('W6 profiles schema changed')
    profiles=[]
    for src,expected in zip(data['cases'],STATES):
        c=issue(src);v=verify(c)
        if not v.accepted or c['outcome']!=expected:
            raise RuntimeError('W6 independent replay rejected '+src['id']+': '+str(v))
        profiles.append({'id':src['id'],'certificate':c,
                         'check':{'accepted':v.accepted,'verdict':v.verdict,'detail':v.detail}})
    record={'schema':'agpm-moser-w6-reference-replay-v1','profiles':profiles,
            'maximality_only_in_pinned_fixed_catalog_dyadic_scale':True,
            'new_competitive_bound_claimed':False,'optimal_moser_proved':False,
            'lean_machine_checked':False}
    target=Path(output) if output else ROOT/'evidence/AGPM_MOSER_W6_REFERENCE_REPLAY.json'
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(record,sort_keys=True,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print('RESULT: PASS | W6 2 certified dyadic area-reduction profiles; NO optimal Moser claim')
    print('RECEIPT_SHA256:',digest(record))
    for p in profiles:
        c=p['certificate']
        print('PROFILE:',p['id'],c['outcome'],
            'dyadic=',str(c['final_passing_numerator'])+'/1024',
            'area=',c['baseline_area_exact'],'->',c['best_area_exact'],
            'reduction=',c['area_reduction_fraction_of_baseline'])
    return record

if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else None)
