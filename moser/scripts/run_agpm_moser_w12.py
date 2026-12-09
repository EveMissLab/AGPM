"""Offline W12 deterministic finite-net producer with independent W11 parent gate."""
from __future__ import annotations
from pathlib import Path
import argparse,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w12_core import PARENT_SHA
from eml_t2a.agpm.moser_w12_prover import issue
from eml_t2a.agpm.moser_w12_checker import verify,digest


def parent_gate():
    from eml_t2a.agpm.moser_w11_checker import verify as verify11
    parent_path=ROOT/'evidence/AGPM_MOSER_W11_REFERENCE_REPLAY.json'
    if not parent_path.is_file():raise RuntimeError('W11 parent receipt absent')
    parent=json.loads(parent_path.read_text(encoding='utf-8'))
    if (digest(parent)!=PARENT_SHA or parent.get('schema')!='agpm-moser-w11-reference-replay-v1'):
        raise RuntimeError('W11 parent checksum/schema changed')
    rows=parent.get('profiles')
    if type(rows) is not list or len(rows)!=2:raise RuntimeError('W11 parent profile count changed')
    if [v.get('id') for v in rows]!=['complete_61_cayley_quadratic','budget_40_cayley_quadratic']:
        raise RuntimeError('W11 canonical profiles missing')
    for row in rows:
        result=verify11(row['certificate'])
        if not result.accepted:raise RuntimeError('W11 pinned parent failed independent checker '+result.detail)
    if rows[0]['certificate']['examined_paths']!=1089:
        raise RuntimeError('W11 canonical full dictionary missing')
    print('PARENT: PASS | W11 canonical SHA and 2 independently rechecked profiles')


def run(output=None,standalone=False):
    if standalone:print('PARENT: NOT ATTESTED | W12 standalone research smoke only')
    else:parent_gate()
    examples=json.loads((ROOT/'examples/agpm_moser_w12_affine_cases.json').read_text('utf-8'))
    if (type(examples) is not dict or set(examples)!= {'schema','cases'}
        or examples['schema']!='agpm-moser-w12-source-cases-v1'
        or type(examples['cases']) is not list or len(examples['cases'])!=2):
        raise ValueError('W12 source examples malformed')
    profiles=[]
    for s in examples['cases']:
        cert=issue(s)
        v=verify(cert)
        if not v.accepted:raise RuntimeError('W12 independent checker rejected: '+v.detail)
        profiles.append({'id':s['id'],'certificate':cert,
                         'check':{'accepted':v.accepted,'verdict':v.verdict,'detail':v.detail}})
    receipt={'schema':'agpm-moser-w12-reference-replay-v1',
             'parent_w11_replay_sha256':PARENT_SHA,'profiles':profiles,
             'finite_dictionary_total':1089,'angle_cells':63,
             'no_optimum_or_competitive_bound_claim':True,
             'm15_native_crosscheck_executed':False,
             'analytic_w3_bridge_not_lean_checked':True,
             'parent_attestation_embedded':False}
    dest=Path(output) if output else ROOT/'evidence/AGPM_MOSER_W12_REFERENCE_REPLAY.json'
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(receipt,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8')
    for row in profiles:
        c=row['certificate']
        print('PROFILE:',row['id'],c['outcome'],'paths',c['examined_paths'],
              'angles',len(c['angle_cells']), 'new_angle_paths',c['new_angle_placements'],
              'affine_nonconstant',c['nonconstant_affine_placements'],
              'area',c['old_area_exact'],'->',c['new_area_exact'])
    print('RESULT: PASS | AGPM-MOSER-W12 exact affine Cayley translation; bounded finite net, NOT Moser optimum')
    print('RECEIPT_SHA256:',digest(receipt))
    return receipt

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--out');ap.add_argument('--standalone-smoke',action='store_true')
    args=ap.parse_args();run(args.out,args.standalone_smoke)
