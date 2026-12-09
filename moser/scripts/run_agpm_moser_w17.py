"""W17 deterministic receipt producer; standalone outputs remain parent-conditional."""
from __future__ import annotations
from pathlib import Path
import sys,json,argparse
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w17_prover import produce
from eml_t2a.agpm.moser_w17_checker import verify
from eml_t2a.agpm.moser_w16_checker import digest


def run(repo_root=None,output=None):
    base=Path(repo_root) if repo_root else ROOT
    src=json.loads((ROOT/'examples/agpm_moser_w17_directional_cases.json').read_text('utf-8'))
    if type(src) is not dict or set(src)!={'schema','cases'} or src['schema']!='agpm-moser-w17-source-list-v1' or len(src['cases'])!=2:
        raise RuntimeError('invalid source list')
    parent=json.loads((base/'evidence/AGPM_MOSER_W16_REFERENCE_REPLAY.json').read_text('utf-8'))
    certs=[]
    for case in src['cases']:
        cert=produce(case,parent)
        verified=verify(cert,parent)
        if not verified.accepted:raise RuntimeError('W17 independent checker rejected '+verified.detail)
        certs.append({'id':case['id'],'certificate':cert,
                      'check':{'accepted':verified.accepted,'verdict':verified.verdict,'detail':verified.detail}})
        print('PROFILE:',case['id'],cert['outcome'],
              'inherited paths',cert['transferred_paths_count'],
              'area',cert['old_area_exact'],'->',cert['new_area_exact'])
    summary={'schema':'agpm-moser-w17-reference-replay-v1',
             'parent_w15_sha256':'0a57f889fab603305a30c3b4269edb02f6554f699370913c6ed1e42e6c7373ec',
             'parent_w16_sha256':'ed35914a866e6dfd7e230951c200ce51af3eccad96c3a0fc89f1ea1a2b2732d3',
             'parent_w16_commit':'e0037d5813285ec48d8a7848bd0d2bd17a0c6512',
             'profiles':certs,'main_conditional_on_w15_original_replay':True,
             'w16_original_checked':True,
             'w15_original_replayed_by_producer':False,
             'new_moser_optimum_proved':False,
             'competitive_new_moser_bound_proved':False,
             'machine_formalized':False}
    path=Path(output) if output else base/'evidence/AGPM_MOSER_W17_REFERENCE_REPLAY.json'
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(summary,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8')
    print('RECEIPT_SHA256:',digest(summary))
    print('RESULT: PASS | W17 producer-free conditional directional mesh support transfer; no optimum proof')
    return summary

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--repo-root');p.add_argument('--out');a=p.parse_args()
    run(a.repo_root,a.out)
