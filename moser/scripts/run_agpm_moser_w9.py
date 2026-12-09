"""Offline deterministic W9 receipt generator and independent checker."""
from __future__ import annotations
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w9_prover import issue
from eml_t2a.agpm.moser_w9_checker import verify
from eml_t2a.agpm.moser_w9_core import PARENT_REPLAY_SHA,PARENT_MAIN_SHA
from eml_t2a.agpm.moser_w0_core import digest


def run(output=None):
    data=json.loads((ROOT/'examples/agpm_moser_w9_joint_cases.json').read_text(encoding='utf-8'))
    if (type(data) is not dict or set(data)!={'schema','cases'} or
            data['schema']!='agpm-moser-w9-examples-v1' or
            type(data['cases']) is not list or len(data['cases'])!=2):
        raise RuntimeError('W9 example grammar mismatch')
    old=json.loads((ROOT/'evidence/AGPM_MOSER_W8_REFERENCE_REPLAY.json').read_text(encoding='utf-8'))
    if old.get('schema')!='agpm-moser-w8-reference-replay-v1' or digest(old)!=PARENT_REPLAY_SHA:
        raise RuntimeError('W8 parent receipt hash/schema mismatch')
    selected=[r['certificate'] for r in old['profiles'] if r['id']=='complete_rational_normal_tilt_descent']
    if len(selected)!=1 or digest(selected[0])!=PARENT_MAIN_SHA:
        raise RuntimeError('W8 complete certificate not uniquely pinned')
    expected=('CERTIFIED_JOINT_FINITE_CATALOG_AREA_WINNER',
              'CERTIFIED_JOINT_BUDGETED_CATALOG_IMPROVEMENT')
    rows=[]
    for src,status in zip(data['cases'],expected):
        cert=issue(src,selected[0]);v=verify(cert)
        if not v.accepted or cert['outcome']!=status:
            raise RuntimeError(f'W9 certificate was rejected: {src["id"]}: {v}')
        rows.append({'id':src['id'],'certificate':cert,
                     'check':{'accepted':v.accepted,'verdict':v.verdict,'detail':v.detail}})
    result={'schema':'agpm-moser-w9-reference-replay-v1',
            'parent_w8_replay_sha256':PARENT_REPLAY_SHA,'profiles':rows,
            'finite_dictionary_total':1089,'finite_candidate_catalog_size':17,
            'unrestricted_angle_search_proved':False,'global_moser_optimum_proved':False,
            'competitive_new_moser_bound_proved':False,'lean_machine_checked':False}
    out=Path(output) if output else ROOT/'evidence/AGPM_MOSER_W9_REFERENCE_REPLAY.json'
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8')
    print('RESULT: PASS | W9 joint finite catalog with pathwise translations; NO optimal Moser proof')
    print('RECEIPT_SHA256:',digest(result))
    for row in rows:
        c=row['certificate']
        print('PROFILE:',row['id'],c['outcome'],
            'catalog='+str(len(c['candidate_catalog']))+'/17',
            'paths='+str(c['dictionary_total_paths']),
            'M1='+str(c['agpm_m1_midpoint_witness_count']),
            'chosen='+str(c['selected_catalog_index']),
            'area='+c['base_area_exact']+' -> '+c['new_area_exact'])
    return result

if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else None)
