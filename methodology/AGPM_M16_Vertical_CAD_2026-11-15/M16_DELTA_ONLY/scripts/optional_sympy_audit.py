"""Optional independent CAS diagnostic, NOT part of the accepted proof kernel."""
from pathlib import Path
import json,sys
from fractions import Fraction
ROOT=Path(__file__).resolve().parents[2];D=ROOT/'M16_DELTA_ONLY'
sys.path.insert(0,str(D/'src'))
from agpm_m16 import producer as p
try:
    import sympy as sp
except ImportError:
    print('M16_OPTIONAL_SYMPY: UNAVAILABLE');sys.exit(2)
X,Y=sp.symbols('x y')

def poly(a):
    return sp.expand(sum(sp.Rational(z.numerator,z.denominator)*X**j for j,z in enumerate(a)))

records=[]
for path in sorted((D/'fixtures').glob('*.json')):
    src=json.loads(path.read_text('utf-8'));parsed,dx,dy=p.parse(src)
    E=p.all_equations(parsed,dx,dy);k=0
    for (a,b) in E:
        for (c,d) in E:
            pa,pb,pc,pd=poly(a),poly(b),poly(c),poly(d)
            expected=sp.expand(pa*pd-pc*pb)
            # A constant-in-y equation drops degree: its actual resultant is NOT
            # the same as the formal degree-one coefficient determinant.
            if pa!=0 and pc!=0:
                got=sp.resultant(pa*Y+pb,pc*Y+pd,Y)
                if sp.expand(got-expected)!=0:raise ValueError('CAS_RESULTANT_MISMATCH_'+src['source_id'])
                k+=1
    factors=p.projection_polys(E);P=p.projection_product(factors)
    symbolic=sp.Poly(poly(P),X)
    counted=symbolic.count_roots(-sp.oo,sp.oo)
    expected=p.distinct_real_root_count(P)
    if counted!=expected:raise ValueError('CAS_STURM_DISAGREEMENT_'+src['source_id'])
    records.append({'id':src['source_id'],'resultant_pairs_checked':k,'real_critical_roots':expected})
(D/'evidence/M16_SYMPY_OPTIONAL_AUDIT.json').write_text(json.dumps({'schema':'agpm-m16-optional-cas-audit-v1','method':'SYMPY_RESULTANT_AND_REAL_ROOT_COUNT_OPTIONAL_NOT_TRUSTED','records':records},ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8')
print('M16_OPTIONAL_SYMPY: PASS | sources='+str(len(records))+' | resultant_checks='+str(sum(r['resultant_pairs_checked'] for r in records)))
