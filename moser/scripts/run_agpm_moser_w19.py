"""W19 deterministic local receipt producer. Original W15 validation is external."""
from __future__ import annotations
from pathlib import Path
import argparse,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w16_checker import digest,canonical
from eml_t2a.agpm.moser_w19_prover import produce
from eml_t2a.agpm.moser_w19_checker import verify
from eml_t2a.agpm import moser_w19_core as core


def run(repo_root=None):
    repo=Path(repo_root) if repo_root else ROOT
    s=json.loads((repo/'examples/agpm_moser_w19_bottleneck_cases.json').read_text('utf-8'))
    if type(s) is not dict or set(s)!={'schema','cases'} or s['schema']!='agpm-moser-w19-source-cases-v1' or len(s['cases'])!=2:
        raise RuntimeError('invalid W19 source fixture')
    r16=json.loads((repo/'evidence/AGPM_MOSER_W16_REFERENCE_REPLAY.json').read_text('utf-8'))
    r18=json.loads((repo/'evidence/AGPM_MOSER_W18_REFERENCE_REPLAY.json').read_text('utf-8'))
    if digest(r16)!=core.P16 or digest(r18)!=core.P18:
        raise RuntimeError('pinned W16/W18 original receipt missing or changed')
    records=[]
    for src,older in zip(s['cases'],r18['profiles']):
        cert=produce(src,older['certificate'],r16)
        v=verify(cert,r16,r18)
        if not v.accepted:raise RuntimeError('W19 independent checker reject: '+v.detail)
        records.append({'id':src['id'],'certificate':cert,
                        'check':{'accepted':True,'verdict':v.verdict,'detail':v.detail}})
        print('PROFILE:',src['id'],'paths',cert['examined_paths'],'facet_cell',len(cert['facet_grid_bounds'])*4,
              'actions',cert['positive_actions_considered'],'area_unchanged',cert['new_container_area_exact'])
    receipt={'schema':'agpm-moser-w19-reference-replay-v1',
        'parent_w18_replay_sha256':core.P18,
        'original_w15_selection_map_sha256':core.ASSIGNMENT_SHA,
        'profiles':records,'w15_original_replay_external':True,
        'conditional_atlas_not_new_area':True,
        'new_moser_optimum_proved':False,'lean_coq_checked':False}
    target=repo/'evidence/AGPM_MOSER_W19_REFERENCE_REPLAY.json'
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_bytes(canonical(receipt))
    print('RECEIPT_SHA256:',digest(receipt))
    print('RESULT: PASS | W19 conditional full/prefix proof bottleneck atlas; no new container or Moser optimum claim')
    return receipt

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--repo-root');a=p.parse_args();run(a.repo_root)
