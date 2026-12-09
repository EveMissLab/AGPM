"""Independent W19 replay; W19 producer and core are never imported."""
from __future__ import annotations
from pathlib import Path
import argparse,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w16_checker import digest
from eml_t2a.agpm.moser_w19_checker import verify,MAP_SHA,P18,P16


def run(repo_root=None):
    repo=Path(repo_root) if repo_root else ROOT
    w16=json.loads((repo/'evidence/AGPM_MOSER_W16_REFERENCE_REPLAY.json').read_text('utf-8'))
    w18=json.loads((repo/'evidence/AGPM_MOSER_W18_REFERENCE_REPLAY.json').read_text('utf-8'))
    obj=json.loads((repo/'evidence/AGPM_MOSER_W19_REFERENCE_REPLAY.json').read_text('utf-8'))
    if (digest(w16)!=P16 or digest(w18)!=P18 or type(obj) is not dict or
        set(obj)!={'schema','parent_w18_replay_sha256','original_w15_selection_map_sha256',
                  'profiles','w15_original_replay_external','conditional_atlas_not_new_area',
                  'new_moser_optimum_proved','lean_coq_checked'} or
        obj['schema']!='agpm-moser-w19-reference-replay-v1' or
        obj['parent_w18_replay_sha256']!=P18 or
        obj['original_w15_selection_map_sha256']!=MAP_SHA or
        obj['w15_original_replay_external'] is not True or
        obj['conditional_atlas_not_new_area'] is not True or
        obj['new_moser_optimum_proved'] is not False or obj['lean_coq_checked'] is not False):
        raise RuntimeError('W19 top-level scope/parent altered')
    rows=obj['profiles']
    if type(rows) is not list or len(rows)!=2 or [r['id'] for r in rows]!=[
       'complete_677_proof_bottleneck_atlas','budget_40_proof_bottleneck_atlas']:
        raise RuntimeError('W19 expected profiles missing')
    for x in rows:
        if type(x) is not dict or set(x)!={'id','certificate','check'}:
            raise RuntimeError('malformed W19 profile')
        verdict=verify(x['certificate'],w16,w18)
        if not verdict.accepted or x['id']!=x['certificate']['source']['id'] or x['check']!={
            'accepted':True,'verdict':verdict.verdict,'detail':verdict.detail}:
            raise RuntimeError('W19 independent replay rejected: '+verdict.detail)
    print('RECEIPT_SHA256:',digest(obj))
    print('RESULT: PASS | W19 two independent advisory-only bottleneck atlas profiles; original W15 gate external')
    return obj

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--repo-root');args=parser.parse_args();run(args.repo_root)
