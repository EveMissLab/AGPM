"""W8 deterministic generator + independent certificate recheck; offline only."""
from __future__ import annotations
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w8_prover import issue
from eml_t2a.agpm.moser_w8_checker import verify
from eml_t2a.agpm.moser_w0_core import digest

STATES=('CERTIFIED_RATIONAL_NORMAL_TILT_GRID_STOP','CERTIFIED_RATIONAL_NORMAL_TILT_BUDGETED_DESCENT')
PARENT_DIGEST='c4a78d19abb1035534eec6d2e50769738ff7c208055dd496f3449e16a78412b3'

def run(output=None):
    cases=json.loads((ROOT/'examples/agpm_moser_w8_normal_tilt_cases.json').read_text(encoding='utf-8'))
    if (type(cases) is not dict or set(cases)!={'schema','cases'} or
        cases['schema']!='agpm-moser-w8-examples-v1' or
        type(cases['cases']) is not list or len(cases['cases'])!=2):
        raise RuntimeError('W8 sample schema invalid')
    old=json.loads((ROOT/'evidence/AGPM_MOSER_W7_REFERENCE_REPLAY.json').read_text(encoding='utf-8'))
    if digest(old)!=PARENT_DIGEST or old.get('schema')!='agpm-moser-w7-reference-replay-v1':
        raise RuntimeError('W7 parent replay bytes/semantics not pinned')
    main=[p['certificate'] for p in old['profiles'] if p['id']=='complete_eight_facet_descent']
    if len(main)!=1:raise RuntimeError('W7 canonical complete profile missing or duplicated')
    records=[]
    for source,state in zip(cases['cases'],STATES):
        cert=issue(source,main[0]);v=verify(cert)
        if not v.accepted or cert['outcome']!=state:
            raise RuntimeError(f'W8 failed on {source["id"]}: {v}')
        records.append({'id':source['id'],'certificate':cert,
                        'check':{'accepted':v.accepted,'verdict':v.verdict,'detail':v.detail}})
    result={'schema':'agpm-moser-w8-reference-replay-v1',
            'pinned_w7_replay_sha256':PARENT_DIGEST,'profiles':records,
            'rational_signed_normal_grid_only':True,
            'global_moser_optimum_proved':False,
            'continuous_local_optimum_proved':False,
            'new_competitive_moser_bound_proved':False,
            'lean_machine_checked':False}
    target=Path(output) if output else ROOT/'evidence/AGPM_MOSER_W8_REFERENCE_REPLAY.json'
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    print('RESULT: PASS | W8 signed rational normal tilts; independently accepted W5 certificates; NO Moser optimum claim')
    print('RECEIPT_SHA256:',digest(result))
    for item in records:
        c=item['certificate'];print('PROFILE:',item['id'],c['outcome'],
            'steps='+str(len(c['search_trace'])),
            'signed_tilt_steps='+str(c['chosen_signed_tilt_steps']),
            'area='+c['base_area_exact']+' -> '+c['new_area_exact'],
            'delta='+c['area_reduction_exact'])
    return result

if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else None)
