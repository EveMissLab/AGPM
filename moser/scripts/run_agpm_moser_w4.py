"""Issue and immediately validate bounded W4 profile receipts (offline)."""
from __future__ import annotations
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w4_prover import issue
from eml_t2a.agpm.moser_w4_checker import verify
from eml_t2a.agpm.moser_w0_core import digest

STATES=('EXHAUSTIVE_MOTION_COVER_CERTIFIED','NOT_EXHAUSTED',
        'FINITE_CATALOG_INSUFFICIENT','EXHAUSTIVE_MOTION_COVER_CERTIFIED')

def run(target=None):
    raw=json.loads((ROOT/'examples/agpm_moser_w4_motion_catalogs.json').read_text(encoding='utf-8'))
    if type(raw) is not dict or set(raw)!={'schema','cases'} or raw['schema']!='agpm-moser-w4-examples-v1' or len(raw['cases'])!=4:
        raise ValueError('incorrect W4 examples')
    records=[]
    for case,state in zip(raw['cases'],STATES):
        receipt=issue(case)
        check=verify(receipt)
        if not check.accepted or receipt['outcome']!=state:
            raise RuntimeError(f'W4 profile rejected: {case["id"]}: {check}')
        records.append({'id':case['id'],'certificate':receipt,
                        'check':{'accepted':check.accepted,'verdict':check.verdict,'detail':check.detail}})
    result={'schema':'agpm-moser-w4-reference-replay-v1','profiles':records,
            'analytic_rounding_lemma_not_mechanically_formalized':True,
            'no_new_competitive_bound':True,'optimal_moser_proved':False,
            'machine_formally_proved':False}
    p=Path(target) if target is not None else ROOT/'evidence/AGPM_MOSER_W4_REFERENCE_REPLAY.json'
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(result,indent=2,sort_keys=True,ensure_ascii=False)+'\n',encoding='utf-8')
    print('RESULT: PASS | W4 four motion-catalog profiles: full SE2, budget-limited, catalog-insufficient, full reflected E2; noncompetitive')
    print('RECEIPT_SHA256:',digest(result))
    for rec in records:
        c=rec['certificate'];print('PROFILE:',rec['id'],c['outcome'],'paths=',len(c['placements']),
            'M1=',c['agpm_m1_witness_count'],'area=',c['container_area_exact'])
    return result

if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else None)
