"""Independent W20 replay. Never imports W20 producer/core or trusts saved verdicts."""
from __future__ import annotations
from pathlib import Path
import argparse,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w20_checker import verify,digest,P19,P16

def run(repo_root=None):
    repo=Path(repo_root).resolve() if repo_root else ROOT
    w19=json.loads((repo/'evidence/AGPM_MOSER_W19_REFERENCE_REPLAY.json').read_text('utf-8'))
    w16=json.loads((repo/'evidence/AGPM_MOSER_W16_REFERENCE_REPLAY.json').read_text('utf-8'))
    data=json.loads((repo/'evidence/AGPM_MOSER_W20_REFERENCE_REPLAY.json').read_text('utf-8'))
    if digest(w19)!=P19 or digest(w16)!=P16:raise RuntimeError('pinned origin receipts missing')
    if type(data) is not dict or set(data)!={'schema','parent_w19_replay_sha256',
        'parent_w16_replay_sha256','profiles','w15_w19_original_parents_external',
        'full_area_claim_conditional_on_parent_gate','new_moser_optimum_proved','lean_coq_checked'}:
        raise RuntimeError('incorrect W20 top-level fields')
    if data['schema']!='agpm-moser-w20-executed-action-reference-replay-v1' or data['parent_w19_replay_sha256']!=P19 or data['parent_w16_replay_sha256']!=P16 or data['w15_w19_original_parents_external'] is not True or data['full_area_claim_conditional_on_parent_gate'] is not True or data['new_moser_optimum_proved'] is not False or data['lean_coq_checked'] is not False:
        raise RuntimeError('promoted unsupported mathematical scope')
    rows=data['profiles']
    if type(rows) is not list or len(rows)!=2 or [x['id'] for x in rows]!=[
        'full_12_path_verified_action','budget_40_verified_action']:
        raise RuntimeError('W20 profile order/count missing')
    for obj in rows:
        if type(obj) is not dict or set(obj)!={'id','certificate','check'}:
            raise RuntimeError('malformed W20 profile')
        res=verify(obj['certificate'],w19,w16)
        if not res.accepted or obj['id']!=obj['certificate']['source']['case_id'] or obj['check']!={'accepted':True,'verdict':res.verdict,'detail':res.detail}:
            raise RuntimeError('W20 receipt rejected: '+res.detail)
    print('RECEIPT_SHA256:',digest(data))
    print('RESULT: PASS | W20 two independently verified action receipts; original W15/W19 native gate is external')
    return data

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--repo-root');a=p.parse_args();run(a.repo_root)
