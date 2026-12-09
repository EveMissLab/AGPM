"""Noncanonical optional SymPy audit; never feeds the trusted checker."""
from pathlib import Path
import sys,json
from fractions import Fraction as Q
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'vendor')]
from agpm_m20 import algebra as a

def run():
    import sympy as sp
    x=sp.Symbol('x')
    data=json.loads((ROOT/'evidence/M22_REFERENCE_RECEIPTS.json').read_text('utf-8'))
    old_unknown={'CUBIC_FORALL_FALSE','CUBIC_REPEATED_GENERIC_UNKNOWN','QUARTIC_SHARED_GENERIC_UNKNOWN','UNSUPPORTED_CUBIC_X_CRITICAL'}
    report=[]
    for case in data['cases']:
        if case['group']!='m22_new' and case['id'] not in old_unknown:continue
        receipt=case['receipt']
        if receipt['route']!='NORMALIZED_LIFT':raise ValueError('AUDIT_WRONG_ROUTE')
        p=a.read_poly(receipt['proof']['critical_squarefree'])
        sym=sp.Poly(sum(sp.Rational(c.numerator,c.denominator)*x**i for i,c in enumerate(p)),x)
        external=int(sym.count_roots(-sp.oo,sp.oo)) if sym.degree()>0 else 0
        local=a.count(p)
        if external!=local:raise ValueError('SYMPY_STURM_COUNT_DISAGREEMENT')
        report.append({'id':case['id'],'degree':a.degree(p),'exact_root_count':local,'crosscheck':'PASS'})
    return {'schema':'agpm-m22-noncanonical-optional-sympy-crosscheck-v1',
            'checked':len(report),'records':report,'trusted_proof_core':False,
            'claim':'FALSIFICATION_CROSSCHECK_ONLY'}
if __name__=='__main__':
    print(json.dumps(run(),ensure_ascii=False,sort_keys=True,indent=2))
