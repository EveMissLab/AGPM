"""Deterministic W18 reference receipt producer; producer is not a verifier."""
from __future__ import annotations
from pathlib import Path
import sys,json,argparse
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w16_checker import digest,canonical
from eml_t2a.agpm.moser_w17_checker import verify as verify_w17
from eml_t2a.agpm.moser_w18_prover import produce
from eml_t2a.agpm.moser_w18_checker import verify as verify_w18
P17='90aaf5455a731c60a391423985798e7cef21ed9ac49968cc8bc76091e71e1632'
P16='ed35914a866e6dfd7e230951c200ce51af3eccad96c3a0fc89f1ea1a2b2732d3'


def run(repo_root=None):
    root=Path(repo_root) if repo_root else ROOT
    r16=json.loads((root/'evidence/AGPM_MOSER_W16_REFERENCE_REPLAY.json').read_text('utf-8'))
    r17=json.loads((root/'evidence/AGPM_MOSER_W17_REFERENCE_REPLAY.json').read_text('utf-8'))
    if digest(r16)!=P16 or digest(r17)!=P17:
        raise RuntimeError('W16/W17 installed original parent receipts not pinned')
    if [p['id'] for p in r17['profiles']]!=['complete_directional_mesh_tubes','budget_40_directional_prefix']:
        raise RuntimeError('W17 wrong parent profiles')
    examples=json.loads((root/'examples/agpm_moser_w18_angle_resolved_cases.json').read_text('utf-8'))
    if type(examples) is not dict or set(examples)!={'schema','cases'} or examples['schema']!='agpm-moser-w18-sources-v1' or len(examples['cases'])!=2:
        raise RuntimeError('W18 reference sources malformed')
    results=[]
    for source,parent in zip(examples['cases'],r17['profiles']):
        cert17=parent['certificate'];c17=verify_w17(cert17,r16)
        if not c17.accepted or parent['check']!={'accepted':True,'verdict':c17.verdict,'detail':c17.detail}:
            raise RuntimeError('independent W17 parent receipt rejected')
        cert=produce(source,cert17,digest(cert17))
        v=verify_w18(cert,r16)
        if not v.accepted:raise RuntimeError('W18 independent checker rejected: '+v.detail)
        results.append({'id':source['id'],'certificate':cert,
                        'check':{'accepted':True,'verdict':v.verdict,'detail':v.detail}})
        print('PROFILE:',source['id'],cert['claim'],'paths',cert['source_paths_transferred'],
              'angles',len(cert['angle_subset']),'area',cert['old_area_exact'],'->',cert['new_area_exact'])
    obj={'schema':'agpm-moser-w18-reference-replay-v1','parent_w17_replay_sha256':P17,
         'parent_w16_replay_sha256':P16,'parent_w15_replay_sha256':
         '0a57f889fab603305a30c3b4269edb02f6554f699370913c6ed1e42e6c7373ec',
         'profiles':results,'angle_selection_original_parent_check_external':True,
         'original_w15_parent_replayed_by_producer':False,
         'all_677_paths_directly_replayed_by_w18_receipt':False,
         'competitive_moser_bound_proved':False,'moser_optimum_proved':False,
         'lean_coq_checked':False}
    path=root/'evidence/AGPM_MOSER_W18_REFERENCE_REPLAY.json'
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(canonical(obj))
    print('RECEIPT_SHA256:',digest(obj))
    print('RESULT: PASS | W18 conditional W15 four-cell angle-resolved tube transfer; parent original gate separate')
    return obj

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--repo-root');args=a.parse_args();run(args.repo_root)
