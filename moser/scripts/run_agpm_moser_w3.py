"""Deterministic W3 example issuance and immediate independent replay."""
from __future__ import annotations
import json,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
from eml_t2a.agpm.moser_w3_prover import issue
from eml_t2a.agpm.moser_w3_checker import verify
from eml_t2a.agpm.moser_w0_core import digest


def run(dest=None):
    data=json.loads((root/'examples/agpm_moser_w3_finite_dictionaries.json').read_text(encoding='utf-8'))
    if type(data) is not dict or set(data)!={'schema','cases'} or data['schema']!='agpm-moser-w3-examples-v1':
        raise RuntimeError('W3 example schema mismatch')
    if len(data['cases'])!=3:raise RuntimeError('expected three W3 example profiles')
    reports=[]
    expected=['COARSE_NORMALIZED_CLASS_COVER_CERTIFIED','NOT_EXHAUSTED','INSUFFICIENT_IDENTITY_PLACEMENT']
    for case,state in zip(data['cases'],expected):
        cert=issue(case)
        verified=verify(cert)
        if not verified.accepted or cert['outcome']!=state:
            raise RuntimeError(f'W3 certificate rejected or misclassified: {case["id"]} {verified}')
        reports.append({'id':case['id'],'certificate':cert,'check':{'accepted':verified.accepted,'verdict':verified.verdict,'detail':verified.detail}})
    receipt={'schema':'agpm-moser-w3-reference-replay-v1','examples':reports,
             'local_reproduction_required':True,'optimal_moser_proved':False,
             'contains_one_trivial_large_square_cover':True,'no_new_competitive_bound':True,
             'machine_formally_proved':False}
    path=Path(dest) if dest else root/'evidence/AGPM_MOSER_W3_REFERENCE_REPLAY.json'
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(receipt,indent=2,sort_keys=True,ensure_ascii=False)+'\n',encoding='utf-8')
    print('RESULT: PASS | W3 3 profiles | exhaustive coarse square, partial budget, insufficient identity margin | NO Moser optimum proof')
    print('SHA256 receipt:',digest(receipt))
    return receipt

if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else None)
