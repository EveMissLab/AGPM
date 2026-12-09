"""AGPM-Moser W5 deterministic finite-network and angle-cell receipts."""
from __future__ import annotations
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w5_prover import issue
from eml_t2a.agpm.moser_w5_checker import verify
from eml_t2a.agpm.moser_w0_core import digest

STATES=('EXHAUSTIVE_INTERVAL_MOTION_COVER_CERTIFIED','NOT_EXHAUSTED',
        'FINITE_ANGLE_CATALOG_INSUFFICIENT','EXHAUSTIVE_INTERVAL_MOTION_COVER_CERTIFIED')

def run(output=None):
    raw=json.loads((ROOT/'examples/agpm_moser_w5_angle_cells.json').read_text(encoding='utf-8'))
    if type(raw) is not dict or set(raw)!={'schema','cases'} or raw['schema']!='agpm-moser-w5-examples-v1' or type(raw['cases']) is not list or len(raw['cases'])!=len(STATES):
        raise RuntimeError('invalid W5 profile source')
    profiles=[]
    for source,state in zip(raw['cases'],STATES):
        cert=issue(source)
        check=verify(cert)
        if not check.accepted or cert['outcome']!=state:
            raise RuntimeError(f'W5 independent verifier refused {source["id"]}: {check}')
        profiles.append({'id':source['id'],'certificate':cert,
                         'check':{'accepted':check.accepted,'verdict':check.verdict,'detail':check.detail}})
    result={'schema':'agpm-moser-w5-reference-replay-v1','profiles':profiles,
            'analytic_chord_rounding_lemma_not_lean_formalized':True,
            'interval_checker_is_python_not_lean':True,
            'no_competitive_new_bound_claim':True,'moser_optimum_proved':False}
    target=Path(output) if output else ROOT/'evidence/AGPM_MOSER_W5_REFERENCE_REPLAY.json'
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(result,indent=2,sort_keys=True,ensure_ascii=False)+'\n',encoding='utf-8')
    print('RESULT: PASS | W5 4 exact polygon/continuum-angle profiles; NO optimal Moser claim')
    print('RECEIPT_SHA256:',digest(result))
    for row in profiles:
        c=row['certificate']
        print('PROFILE:',row['id'],c['outcome'],'paths=',len(c['placements']),
              'M1=',c['agpm_m1_midpoint_witness_count'],
              'area=',c['container_area_exact'],'SE2=',c['se2_cover_certified_subject_to_bridge'])
    return result

if __name__=='__main__':
    run(sys.argv[1] if len(sys.argv)>1 else None)
