"""Optional external algebraic root count crosscheck, not part of trusted kernel."""
from __future__ import annotations
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def main():
    import sympy as s
    t=s.Symbol('x');obj=json.loads((ROOT/'evidence/M19_REFERENCE_RECEIPTS.json').read_text('utf-8'))
    rows=[]
    for case in obj['cases']:
        rec=case['receipt'];p=rec['proof']['critical_squarefree']
        poly=s.Poly(sum(s.Rational(z)*t**i for i,z in enumerate(p)),t,domain=s.QQ)
        n=int(poly.count_roots(-s.oo,s.oo)) if poly.degree()>0 else 0
        k=len(rec['proof']['x_root_intervals'])
        if n!=k:raise ValueError(f'SYMPY_ROOT_COUNT_DISAGREEMENT: {case["source_id"]}: {n} != {k}')
        rows.append({'source_id':case['source_id'],'sympy_distinct_real_roots':n,'sturm_source_roots':k})
    result={'schema':'agpm-m19-optional-sympy-audit-v1','sympy_version':s.__version__,
           'checked':len(rows),'matched':len(rows),'trusted_core':'STDLIB_ONLY_SYMPY_OPTIONAL',
           'rows':rows,'general_cad':False}
    (ROOT/'evidence/M19_OPTIONAL_SYMPY_AUDIT.json').write_text(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf8',newline='\n')
    print('M19_OPTIONAL_SYMPY: PASS | samples=',len(rows),'independent x-root counts agreed')
if __name__=='__main__':main()
