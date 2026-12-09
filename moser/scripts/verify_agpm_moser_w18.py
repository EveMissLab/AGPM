"""Independent W18 receipt replayer; does not import W18 producer or core."""
from __future__ import annotations
from pathlib import Path
import json,sys,argparse
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w18_checker import verify
from eml_t2a.agpm.moser_w16_checker import digest
P18_PARENT='90aaf5455a731c60a391423985798e7cef21ed9ac49968cc8bc76091e71e1632'
P16='ed35914a866e6dfd7e230951c200ce51af3eccad96c3a0fc89f1ea1a2b2732d3'
P15='0a57f889fab603305a30c3b4269edb02f6554f699370913c6ed1e42e6c7373ec'

def run(repo_root=None,receipt_path=None):
    root=Path(repo_root) if repo_root else ROOT
    parent=json.loads((root/'evidence/AGPM_MOSER_W16_REFERENCE_REPLAY.json').read_text('utf-8'))
    loc=Path(receipt_path) if receipt_path else root/'evidence/AGPM_MOSER_W18_REFERENCE_REPLAY.json'
    x=json.loads(loc.read_text('utf-8'))
    fields={'schema','parent_w17_replay_sha256','parent_w16_replay_sha256','parent_w15_replay_sha256',
            'profiles','angle_selection_original_parent_check_external',
            'original_w15_parent_replayed_by_producer','all_677_paths_directly_replayed_by_w18_receipt',
            'competitive_moser_bound_proved','moser_optimum_proved','lean_coq_checked'}
    if (type(x) is not dict or set(x)!=fields or x['schema']!='agpm-moser-w18-reference-replay-v1' or
        x['parent_w17_replay_sha256']!=P18_PARENT or x['parent_w16_replay_sha256']!=P16 or
        x['parent_w15_replay_sha256']!=P15 or digest(parent)!=P16 or
        x['angle_selection_original_parent_check_external'] is not True or
        any(x[k] is not False for k in ('original_w15_parent_replayed_by_producer',
             'all_677_paths_directly_replayed_by_w18_receipt','competitive_moser_bound_proved',
             'moser_optimum_proved','lean_coq_checked'))):
        raise RuntimeError('forged W18 overview or parent fingerprint')
    rows=x['profiles']
    if type(rows) is not list or len(rows)!=2 or [v['id'] for v in rows]!=[
        'complete_four_cell_angular_error','budget_40_angular_error']:
        raise RuntimeError('incorrect W18 full/budget profiles')
    for item in rows:
        if type(item) is not dict or set(item)!={'id','certificate','check'}:
            raise RuntimeError('malformed W18 profile')
        v=verify(item['certificate'],parent)
        if not v.accepted or item['id']!=item['certificate']['source']['id'] or item['check']!={
            'accepted':True,'verdict':v.verdict,'detail':v.detail}:
            raise RuntimeError('W18 independent receipt verification rejected: '+v.detail)
    print('RECEIPT_SHA256:',digest(x))
    print('RESULT: PASS | W18 two producer-free conditional angle-resolved transfers; original W15 gate required')
    return x

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--repo-root');p.add_argument('--input');a=p.parse_args()
    run(a.repo_root,a.input)
