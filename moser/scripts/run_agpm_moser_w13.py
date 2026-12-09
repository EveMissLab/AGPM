"""W13 offline deterministic receipt producer (parent must be certified first)."""
from __future__ import annotations
from pathlib import Path
import argparse,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w13_prover import issue
from eml_t2a.agpm.moser_w13_checker import verify,sha,PARENT_SHA
from w13_parent_gate import check_parent

def run(out=None,standalone=False):
    if standalone:print('PARENT: NOT ATTESTED | W13 stand-alone exploration only')
    else:
        check_parent()
        print('PARENT: PASS | W12 SHA pinned and two independent certificates replayed')
    doc=json.loads((ROOT/'examples/agpm_moser_w13_piecewise_cases.json').read_text('utf8'))
    if (type(doc) is not dict or set(doc)!={'schema','cases'}
        or doc['schema']!='agpm-moser-w13-sources-v1'
        or type(doc['cases']) is not list or len(doc['cases'])!=2):
        raise RuntimeError('W13 source examples invalid')
    profiles=[]
    for source in doc['cases']:
        cert=issue(source)
        verification=verify(cert)
        if not verification.accepted:
            raise RuntimeError('W13 independent checker rejected: '+verification.detail)
        profiles.append({'id':source['id'],'certificate':cert,
                         'check':{'accepted':verification.accepted,
                                  'verdict':verification.verdict,
                                  'detail':verification.detail}})
    receipt={'schema':'agpm-moser-w13-reference-replay-v1',
             'parent_w12_replay_sha256':PARENT_SHA,
             'profiles':profiles,'finite_dictionary_total':1089,
             'angle_cells':65,'has_general_moser_optimum_proof':False,
             'has_new_competitive_bound':False,
             'w3_analytic_bridge_not_lean_checked':True,
             'native_m15_m18_crosscheck_invoked':False,
             'parent_attestation_embedded':False}
    target=Path(out) if out else ROOT/'evidence/AGPM_MOSER_W13_REFERENCE_REPLAY.json'
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(receipt,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf8')
    for row in profiles:
        cert=row['certificate']
        print('PROFILE:',row['id'],cert['outcome'],
              'paths',cert['examined_paths'],'angle_cells',len(cert['angle_cells']),
              'shifted_paths',cert['new_angle_placements'],
              'nonconstant',cert['nonconstant_piecewise_placements'],
              'area',cert['old_area_exact'],'->',cert['new_area_exact'])
    print('RECEIPT_SHA256:',sha(receipt))
    print('RESULT: PASS | W13 exact two-segment real-Cayley finite-net certificate; NO Moser optimum proof')
    return receipt

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out');p.add_argument('--standalone-smoke',action='store_true')
    a=p.parse_args();run(a.out,a.standalone_smoke)
