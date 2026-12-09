"""Optional SymPy independent real-root-count cross-check; NOT trusted by M21."""
import json,sys
from fractions import Fraction as Q
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from agpm_m21.quad_field import Quadratic
from agpm_m20 import algebra as a
from build_reference import encoded
import sympy as sp
X,Y=sp.symbols('x y')
CASES=[
 ['Y4', [['0'],['0'],['0'],['0'],['1']]],
 ['Y4_MINUS_TWO',[['-2'],['0'],['0'],['0'],['1']]],
 ['Y3_MINUS_X',[['0','-1'],['0'],['0'],['1']]],
 ['Y2_MINUS_X',[['0','-1'],['0'],['1']]],
 ['Y4_PLUS_XY_PLUS_ONE',[['1'],['0','1'],['0'],['0'],['1']]],
 ['Y3_MINUS_THREEY_PLUS_ONE',[['1'],['-3'],['0'],['1']]],
 ['Y2_MINUS_TWO',[['-2'],['0'],['1']]],
 ['Y4_MINUS_X2_PLUS_TWO',[['2','0','-1'],['0'],['0'],['0'],['1']]],
 ['Y3_MINUS_XY',[['0'],['0','-1'],['0'],['1']]],
 ['Y4_PLUS_X2',[['0','0','1'],['0'],['0'],['0'],['1']]],
]

def run():
    rows=[]
    for label,coeffs in CASES:
        p=tuple(a.read_poly(v) for v in coeffs)
        for negative in (False,True):
            iv=(Q(-2),Q(-1)) if negative else (Q(1),Q(2))
            field=Quadratic((Q(-2),Q(0),Q(1)),iv)
            n=field.count(field.from_source(p))
            symalpha=-sp.sqrt(2) if negative else sp.sqrt(2)
            expr=sum(sum(sp.Rational(c.numerator,c.denominator)*symalpha**i for i,c in enumerate(v))*Y**j for j,v in enumerate(p))
            expected=int(sp.Poly(expr,Y,extension=sp.sqrt(2)).count_roots(-sp.oo,sp.oo))
            if n!=expected:raise ValueError('EXTERNAL_SYMPY_ROOT_COUNT_DISAGREEMENT: '+label)
            rows.append({'case':label,'negative_root':negative,'m21_distinct_real_roots':n,'sympy_distinct_real_roots':expected,'consistent':True})
    return {'schema':'agpm-m21-optional-external-audit-v1','sympy_version':sp.__version__,'trusted_core':False,'claims':rows,'all_match':True,'rh_proved':False,'general_cad':False}
if __name__=='__main__':
    obj=run();(ROOT/'evidence/M21_OPTIONAL_SYMPY_AUDIT.json').write_bytes(encoded(obj))
    print(f'M21_OPTIONAL_SYMPY: PASS | root_count_comparisons={len(obj["claims"])} | noncanonical_external_crosscheck_only')
