"""W7 deterministic producer, authentic local W6-parent evidence, independent checks."""
from __future__ import annotations
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w7_prover import issue
from eml_t2a.agpm.moser_w7_checker import verify
from eml_t2a.agpm.moser_w0_core import digest

STATES=('CERTIFIED_EIGHT_FACET_GRID_LOCAL_STOP','CERTIFIED_EIGHT_FACET_BUDGETED_DESCENT')

def run(output=None):
    cases=json.loads((ROOT/'examples/agpm_moser_w7_facet_descent_cases.json').read_text(encoding='utf-8'))
    if (type(cases) is not dict or set(cases)!={'schema','cases'} or
        cases['schema']!='agpm-moser-w7-examples-v1' or type(cases['cases']) is not list or
        len(cases['cases'])!=2):
        raise RuntimeError('W7 example definitions invalid')
    prior=json.loads((ROOT/'evidence/AGPM_MOSER_W6_REFERENCE_REPLAY.json').read_text(encoding='utf-8'))
    if type(prior) is not dict or prior.get('schema')!='agpm-moser-w6-reference-replay-v1':
        raise RuntimeError('W6 canonical parent replay missing or invalid')
    matches=[r['certificate'] for r in prior['profiles'] if r['id']=='complete_se2_dyadic_threshold']
    if len(matches)!=1:raise RuntimeError('W6 pinned parent profile not found exactly once')
    parent=matches[0]['best_w5_certificate']
    entries=[]
    for src,expected in zip(cases['cases'],STATES):
        cert=issue(src,parent)
        check=verify(cert)
        if not check.accepted or cert['outcome']!=expected:
            raise RuntimeError('W7 replay failed: '+src['id']+' | '+str(check))
        entries.append({'id':src['id'],'certificate':cert,
                        'check':{'accepted':check.accepted,'verdict':check.verdict,'detail':check.detail}})
    result={'schema':'agpm-moser-w7-reference-replay-v1','profiles':entries,
            'limited_to_pinned_eight_facet_search':True,
            'global_moser_optimum_proved':False,
            'new_competitive_moser_bound_proved':False,
            'lean_machine_checked':False}
    target=Path(output) if output else ROOT/'evidence/AGPM_MOSER_W7_REFERENCE_REPLAY.json'
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8')
    print('RESULT: PASS | W7 2 exact eight-facet descent profiles; NO Moser optimum claim')
    print('RECEIPT_SHA256:',digest(result))
    for entry in entries:
        c=entry['certificate']
        print('PROFILE:',entry['id'],c['outcome'],
              'steps='+str(len(c['search_trace'])),'facet_offsets='+str(c['chosen_offset_steps']),
              'area='+c['base_area_exact']+' -> '+c['new_area_exact'],
              'fraction='+c['area_reduction_fraction'])
    return result

if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else None)
