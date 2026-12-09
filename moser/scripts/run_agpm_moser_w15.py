"""Produce W15 receipts, replay every receipt with independent math checker."""
from __future__ import annotations
from pathlib import Path
import sys,json,argparse
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w15_prover import issue
from eml_t2a.agpm.moser_w15_checker import verify
from eml_t2a.agpm.moser_w14_checker import sha
from w15_parent_gate import check_parent

def run(output=None):
    parent=check_parent()
    cases=json.loads((ROOT/'examples/agpm_moser_w15_joint_dual_cases.json').read_text('utf8'))
    if (type(cases) is not dict or set(cases)!=set(['schema','cases']) or
        cases['schema']!='agpm-moser-w15-sources-v1' or len(cases['cases'])!=2):
        raise RuntimeError('W15 source examples malformed')
    records=[]
    for src in cases['cases']:
        cert=issue(src,parent)
        checked=verify(cert,parent)
        if not checked.accepted:raise RuntimeError('W15 independent checker reject: '+checked.detail)
        records.append({'id':src['id'],'certificate':cert,'check':{'accepted':True,
                        'verdict':checked.verdict,'detail':checked.detail}})
        print('PROFILE:',src['id'],cert['outcome'],'paths',cert['examined_retained_paths'],
              'old+new excluded 364+48','area',cert['prior_area_exact'],'->',cert['area_exact'])
    receipt={'schema':'agpm-moser-w15-reference-replay-v1','parent_w14_replay_sha256':
             '227683b464a98f2d64a6c18a5d1e12d10e7b79230fa6828296af24e9946c004f',
             'finite_dictionary_total':1089,'pairwise_excluded':364,'joint_additional_excluded':48,
             'remaining_paths':677,'profiles':records,'native_m15_m21_checked':False,
             'w3_bridge_not_lean_checked':True,'has_general_moser_optimum_proof':False,
             'has_new_competitive_bound':False,'parent_attestation_embedded':False}
    dest=Path(output) if output else ROOT/'evidence/AGPM_MOSER_W15_REFERENCE_REPLAY.json'
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(receipt,sort_keys=True,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print('RECEIPT_SHA256:',sha(receipt))
    print('RESULT: PASS | W15 48 additional exact joint-source exclusions + 677 SE2 placements; NO Moser optimum proof')
    return receipt

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--out');a=parser.parse_args();run(a.out)
