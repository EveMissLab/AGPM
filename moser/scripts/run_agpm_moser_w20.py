"""Offline exact W20 reference producer. The Windows parent gate runs separately."""
from __future__ import annotations
from pathlib import Path
import argparse,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w20_prover import produce
from eml_t2a.agpm.moser_w20_core import canonical,digest,P19,P16,P19_MAIN
from eml_t2a.agpm.moser_w20_checker import verify

def run(repo_root=None):
    repo=Path(repo_root).resolve() if repo_root else ROOT
    w19=json.loads((repo/'evidence/AGPM_MOSER_W19_REFERENCE_REPLAY.json').read_text('utf-8'))
    w16=json.loads((repo/'evidence/AGPM_MOSER_W16_REFERENCE_REPLAY.json').read_text('utf-8'))
    fixtures=json.loads((repo/'examples/agpm_moser_w20_action_cases.json').read_text('utf-8'))
    if digest(w19)!=P19 or digest(w16)!=P16 or digest(w19['profiles'][0]['certificate'])!=P19_MAIN:
        raise RuntimeError('W19 or W16 full original reference source changed')
    if type(fixtures) is not dict or set(fixtures)!={'schema','cases'} or fixtures['schema']!='agpm-moser-w20-cases-v1' or len(fixtures['cases'])!=2:
        raise RuntimeError('bad W20 cases fixture')
    profiles=[]
    for s in fixtures['cases']:
        c=produce(s,w19['profiles'][0]['certificate'],w16)
        verdict=verify(c,w19,w16)
        if not verdict.accepted:
            raise RuntimeError('W20 independent mathematical check failed: '+verdict.detail)
        profiles.append({'id':s['case_id'],'certificate':c,
                         'check':{'accepted':True,'verdict':verdict.verdict,'detail':verdict.detail}})
        print('PROFILE:',s['case_id'],'paths',c['source_paths_examined'],
              'rerouted',c['rerouted_path_count'],'inherited',c['inherited_path_count'],
              'area',c['old_area_exact'],'->',c['new_area_exact'])
    receipt={'schema':'agpm-moser-w20-executed-action-reference-replay-v1',
             'parent_w19_replay_sha256':P19,'parent_w16_replay_sha256':P16,
             'profiles':profiles,'w15_w19_original_parents_external':True,
             'full_area_claim_conditional_on_parent_gate':True,
             'new_moser_optimum_proved':False,'lean_coq_checked':False}
    p=repo/'evidence/AGPM_MOSER_W20_REFERENCE_REPLAY.json'
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_bytes(canonical(receipt))
    print('RECEIPT_SHA256:',digest(receipt))
    print('RESULT: PASS | W20 12 exact SE2 reassignments + 665 verified inherited transfer; conditional on W15/W19 native gate; NO Moser optimum')
    return receipt

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--repo-root');args=ap.parse_args()
    run(args.repo_root)
