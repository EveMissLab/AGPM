"""Produce two W14 receipts and accept only after independent mathematical replay."""
from __future__ import annotations
from pathlib import Path
import sys,json,argparse
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w14_prover import issue
from eml_t2a.agpm.moser_w14_checker import verify,sha
from w14_parent_gate import check_parent


def run(output=None):
    main=check_parent()
    record=json.loads((ROOT/'examples/agpm_moser_w14_lipschitz_filtered_cases.json').read_text('utf8'))
    if type(record) is not dict or set(record)!={'schema','cases'} or record['schema']!='agpm-moser-w14-sources-v1' or type(record['cases']) is not list or len(record['cases'])!=2:
        raise RuntimeError('invalid W14 source examples')
    profiles=[]
    for src in record['cases']:
        cert=issue(src,main)
        checked=verify(cert)
        if not checked.accepted:raise RuntimeError('W14 verifier rejected '+src['id']+': '+checked.detail)
        profiles.append({'id':src['id'],'certificate':cert,
                         'check':{'accepted':True,'verdict':checked.verdict,'detail':checked.detail}})
        print('PROFILE:',src['id'],cert['outcome'],
              'retained',cert['examined_retained_paths'],'pruned',cert['liftability_excluded_count'],
              'four-segment',cert['four_segment_placements'],
              'area',cert['prior_area_exact'],'->',cert['area_exact'])
    receipt={'schema':'agpm-moser-w14-reference-replay-v1',
             'parent_w13_replay_sha256':'a5552cd15b766227d9bf88776a9ed113e9c4b46b42086c9b91661ea6dfb498c1',
             'finite_dictionary_total':1089,'pruned_paths':364,'retained_paths':725,
             'profiles':profiles,'has_general_moser_optimum_proof':False,
             'has_new_competitive_bound':False,'w3_analytic_bridge_not_lean_checked':True,
             'native_m15_m20_crosscheck_invoked':False,'parent_attestation_embedded':False}
    dest=Path(output) if output else ROOT/'evidence/AGPM_MOSER_W14_REFERENCE_REPLAY.json'
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(receipt,indent=2,sort_keys=True,ensure_ascii=False)+'\n',encoding='utf8')
    print('RECEIPT_SHA256:',sha(receipt))
    print('RESULT: PASS | AGPM-MOSER-W14 necessary Lipschitz source-liftability pruning; NOT Moser optimum')
    return receipt

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--out');a=ap.parse_args();run(a.out)
