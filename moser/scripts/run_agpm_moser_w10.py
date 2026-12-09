"""W10 deterministic receipt generator; standalone research smoke requires explicit flag."""
from __future__ import annotations
from pathlib import Path
import argparse,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w10_prover import issue
from eml_t2a.agpm.moser_w10_checker import verify
from eml_t2a.agpm.moser_w10_core import digest,PARENT_SHA


def parent_gate():
    parent_path=ROOT/'evidence/AGPM_MOSER_W9_REFERENCE_REPLAY.json'
    parent=json.loads(parent_path.read_text(encoding='utf-8'))
    if digest(parent)!=PARENT_SHA or parent.get('schema')!='agpm-moser-w9-reference-replay-v1':
        raise RuntimeError('W9 pinned parent replay hash or schema mismatch')
    main=[r['certificate'] for r in parent['profiles'] if r['id']=='complete_joint_catalog']
    if len(main)!=1 or main[0].get('outcome')!='CERTIFIED_JOINT_FINITE_CATALOG_AREA_WINNER':
        raise RuntimeError('W9 complete main profile unavailable')
    from eml_t2a.agpm.moser_w9_checker import verify as check_w9
    verdict=check_w9(main[0])
    if not verdict.accepted:raise RuntimeError('W9 main certificate independently rejected: '+str(verdict))
    print('PARENT: PASS | W9 canonical receipt SHA256 pinned and complete parent independently rechecked')


def run(output=None,standalone=False):
    if not standalone:parent_gate()
    else:print('PARENT: NOT ATTESTED | standalone W10 geometry research smoke only')
    raw=json.loads((ROOT/'examples/agpm_moser_w10_refined_angular_cases.json').read_text(encoding='utf-8'))
    if set(raw)!={'schema','cases'} or raw['schema']!='agpm-moser-w10-source-cases-v1' or len(raw['cases'])!=2:
        raise ValueError('W10 source case list changed')
    profiles=[]
    for src in raw['cases']:
        cert=issue(src)
        result=verify(cert)
        if not result.accepted:raise RuntimeError('W10 independent checker rejected: '+str(result))
        profiles.append({'id':src['id'],'certificate':cert,
                         'check':{'accepted':result.accepted,'verdict':result.verdict,'detail':result.detail}})
    obj={'schema':'agpm-moser-w10-reference-replay-v1',
         'parent_w9_replay_sha256':PARENT_SHA,
         'profiles':profiles,
         'finite_dictionary_total':1089,'refined_cayley_subcells':32,
         'no_global_moser_optimum_claim':True,
         'analytic_w3_bridge_not_lean_checked':True,
         'parent_attestation_stored_in_receipt':False}
    output=Path(output) if output else ROOT/'evidence/AGPM_MOSER_W10_REFERENCE_REPLAY.json'
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8')
    print('RESULT: PASS | W10 bounded 32-subcell exact SE2 net; NO optimal Moser proof')
    print('RECEIPT_SHA256:',digest(obj))
    for row in profiles:
        cert=row['certificate']
        print('PROFILE:',row['id'],cert['outcome'], 'paths='+str(cert['examined_paths']),
              'angle_subcells=32','area='+cert['old_area_exact']+' -> '+cert['new_area_exact'],
              'next_grid_gap='+str((cert['next_erosion_probe'] or {}).get('first_catalog_gap_path_index')))
    return obj


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',default=None)
    parser.add_argument('--standalone-smoke',action='store_true',help='Skip the W9 parent attest gate; research-only')
    args=parser.parse_args()
    run(args.out,args.standalone_smoke)
