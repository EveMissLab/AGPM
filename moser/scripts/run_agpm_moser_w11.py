"""Deterministic W11 replay; requires W10 parent attestation unless explicit smoke."""
from __future__ import annotations
from pathlib import Path
import argparse,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w11_prover import issue
from eml_t2a.agpm.moser_w11_checker import verify
from eml_t2a.agpm.moser_w11_core import digest,PARENT_SHA


def parent_gate():
    from eml_t2a.agpm.moser_w10_checker import verify as verify10
    source=ROOT/'evidence/AGPM_MOSER_W10_REFERENCE_REPLAY.json'
    if not source.is_file():raise RuntimeError('W10 parent receipt absent; cannot attest')
    parent=json.loads(source.read_text(encoding='utf-8'))
    if digest(parent)!=PARENT_SHA or parent.get('schema')!='agpm-moser-w10-reference-replay-v1':
        raise RuntimeError('W10 parent SHA/schema mismatch')
    complete=[row['certificate'] for row in parent['profiles']
              if row.get('id')=='complete_32_subcell_uniform_erosion']
    if len(complete)!=1:raise RuntimeError('W10 complete profile missing')
    v=verify10(complete[0])
    if not v.accepted:raise RuntimeError('W10 independent parent check rejected: '+str(v))
    print('PARENT: PASS | W10 pinned replay digest + independently verified complete certificate')


def run(output=None,standalone=False):
    if standalone:print('PARENT: NOT ATTESTED | standalone W11 research smoke only')
    else:parent_gate()
    inputs=json.loads((ROOT/'examples/agpm_moser_w11_exact_quadratic_cases.json').read_text('utf-8'))
    if (type(inputs) is not dict or set(inputs)!= {'schema','cases'} or
        inputs['schema']!='agpm-moser-w11-source-cases-v1' or
        type(inputs['cases']) is not list or len(inputs['cases'])!=2):
        raise ValueError('W11 source list malformed')
    profiles=[]
    for src in inputs['cases']:
        certificate=issue(src)
        verdict=verify(certificate)
        if not verdict.accepted:raise RuntimeError(f'W11 independent checker rejected: {verdict}')
        profiles.append({'id':src['id'],'certificate':certificate,
                         'check':{'accepted':verdict.accepted,'verdict':verdict.verdict,'detail':verdict.detail}})
    receipt={'schema':'agpm-moser-w11-reference-replay-v1','parent_w10_replay_sha256':PARENT_SHA,
             'profiles':profiles,'finite_dictionary_total':1089,'cayley_cells':61,
             'no_global_moser_optimum_claim':True,'native_m15_checker_executed':False,
             'analytic_w3_bridge_not_lean_checked':True,'parent_attestation_embedded':False}
    path=Path(output) if output else ROOT/'evidence/AGPM_MOSER_W11_REFERENCE_REPLAY.json'
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(receipt,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8')
    print('RESULT: PASS | W11 exact quadratic SE2 finite-net rational angular extension; NOT an optimal Moser proof')
    print('RECEIPT_SHA256:',digest(receipt))
    for p in profiles:
        c=p['certificate']
        print('PROFILE:',p['id'],c['outcome'],'paths='+str(c['examined_paths']),
              'angles=61','new_used='+str(c['new_angle_usage']),
              'area='+c['baseline_area_exact']+' -> '+c['new_area_exact'],
              'next_envelope_gap='+str((c['next_erosion_envelope_probe'] or {}).get('first_envelope_catalog_gap_path_index')))
    return receipt

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out')
    p.add_argument('--standalone-smoke',action='store_true')
    a=p.parse_args();run(a.out,a.standalone_smoke)
