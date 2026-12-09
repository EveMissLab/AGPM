"""Standalone W17 reference independent replayer; no W17 producer imports."""
from __future__ import annotations
from pathlib import Path
import sys,json,argparse
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w17_checker import verify
from eml_t2a.agpm.moser_w16_checker import digest


def run(repo_root=None,input=None):
    base=Path(repo_root) if repo_root else ROOT
    parent=json.loads((base/'evidence/AGPM_MOSER_W16_REFERENCE_REPLAY.json').read_text('utf-8'))
    p=Path(input) if input else base/'evidence/AGPM_MOSER_W17_REFERENCE_REPLAY.json'
    rec=json.loads(p.read_text('utf-8'))
    expected={'schema','parent_w15_sha256','parent_w16_sha256','parent_w16_commit',
              'profiles','main_conditional_on_w15_original_replay','w16_original_checked',
              'w15_original_replayed_by_producer','new_moser_optimum_proved',
              'competitive_new_moser_bound_proved','machine_formalized'}
    if (type(rec) is not dict or set(rec)!=expected or
        rec['schema']!='agpm-moser-w17-reference-replay-v1' or
        rec['parent_w15_sha256']!='0a57f889fab603305a30c3b4269edb02f6554f699370913c6ed1e42e6c7373ec' or
        rec['parent_w16_sha256']!='ed35914a866e6dfd7e230951c200ce51af3eccad96c3a0fc89f1ea1a2b2732d3' or
        rec['parent_w16_commit']!='e0037d5813285ec48d8a7848bd0d2bd17a0c6512' or
        rec['main_conditional_on_w15_original_replay'] is not True or
        rec['w16_original_checked'] is not True or
        any(rec[k] is not False for k in ('w15_original_replayed_by_producer',
        'new_moser_optimum_proved','competitive_new_moser_bound_proved','machine_formalized'))):
        raise RuntimeError('invalid W17 summary or unsupported theorem promotion')
    rows=rec['profiles']
    if type(rows) is not list or [x.get('id') for x in rows]!=[
        'complete_directional_mesh_tubes','budget_40_directional_prefix']:
        raise RuntimeError('missing W17 profiles')
    for row in rows:
        if type(row) is not dict or set(row)!={'id','certificate','check'}:
            raise RuntimeError('bad reference profile')
        c=row['certificate'];check=verify(c,parent)
        if (not check.accepted or row['id']!=c['source']['id'] or
            row['check']!={'accepted':True,'verdict':check.verdict,'detail':check.detail}):
            raise RuntimeError('W17 independent check rejected '+check.detail)
    print('RECEIPT_SHA256:',digest(rec))
    print('RESULT: PASS | W17 two conditional source-support transfers independently replayed; W15 original gate separate')
    return rec

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--repo-root');p.add_argument('--input');a=p.parse_args()
    run(a.repo_root,a.input)
