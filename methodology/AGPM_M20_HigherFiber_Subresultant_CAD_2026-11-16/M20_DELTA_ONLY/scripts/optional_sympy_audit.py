"""Extra falsification check; SymPy NOT part of trusted checker or build."""
from __future__ import annotations
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from agpm_m20 import source as s,algebra as a
from agpm_m20.independent_checker import subres_again

def check():
    import sympy as sy
    x,y=sy.symbols('x y');nres=0;nroots=0;nchains=0
    for fp in sorted((ROOT/'fixtures').glob('*.json'),key=lambda p:p.name):
        src=json.loads(fp.read_bytes());polys,_,_=s.parse(src)
        for i,p in enumerate(polys):
            if len(p)<2:continue
            q=a.bivar_derivative(p)
            if len(q)<2:continue
            pairs=[(p,q)]+[(p,polys[j]) for j in range(i+1,len(polys)) if len(polys[j])>1]
            for p0,q0 in pairs:
                sp=sum(sy.Rational(c.numerator,c.denominator)*x**e*y**k for k,coef in enumerate(p0) for e,c in enumerate(coef))
                sq=sum(sy.Rational(c.numerator,c.denominator)*x**e*y**k for k,coef in enumerate(q0) for e,c in enumerate(coef))
                ours=subres_again(p0,q0)
                expect=sy.expand(sy.resultant(sp,sq,y));first=sy.expand(sum(sy.Rational(c.numerator,c.denominator)*x**e for e,c in enumerate(ours[0][0])))
                if expect!=first:raise ValueError('SYMPY_RESULTANT_MISMATCH_'+fp.name)
                nres+=1;nchains+=sum(len(z) for z in ours)
    result={'schema':'agpm-m20-optional-sympy-audit-v1','sources':len(list((ROOT/'fixtures').glob('*.json'))),
            'resultants_crosschecked':nres,'subresultant_coefficient_polynomials_constructed':nchains,
            'status':'SYMPY_RESULTANT_CROSSCHECK_PASS_NOT_TRUSTED_KERNEL'}
    return result

if __name__=='__main__':
    r=check()
    from agpm_m20.algebra import canonical
    if '--write' in sys.argv:
        (ROOT/'evidence/M20_OPTIONAL_SYMPY_AUDIT.json').write_bytes(canonical(r))
    print('M20_OPTIONAL_SYMPY:',r)
